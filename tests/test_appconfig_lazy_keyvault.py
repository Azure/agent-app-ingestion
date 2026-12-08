"""Key Vault references in shared labels are resolved only when their key is read.

The shared ``agent-lz`` label also carries other components' Key Vault
references (for example the native UI's OAuth client secret). Eager resolution
at load required read access to secrets this service never uses, so startup
failed with Forbidden and the replica restarted indefinitely.
"""

import logging
import types

import pytest
from azure.appconfiguration import SecretReferenceConfigurationSetting
from azure.appconfiguration.provider._key_vault._secret_provider import SecretProvider
from azure.core.exceptions import HttpResponseError
from tenacity import wait_none

from tools import appconfig
from tools.appconfig import AppConfigClient

OWN = "https://kv-fixture.vault.azure.net/secrets/AUDIT-HMAC-KEY"
FOREIGN = "https://kv-fixture.vault.azure.net/secrets/UI-OAUTH-CLIENT-SECRET"


def test_constructor_defers_key_vault_resolution(monkeypatch):
    captured = {}

    def fake_load(**kwargs):
        captured.update(kwargs)
        return {}

    monkeypatch.setenv("APP_CONFIG_ENDPOINT", "https://example.azconfig.io")
    monkeypatch.setattr(appconfig, "_provider_load", fake_load)
    AppConfigClient()
    options = captured["key_vault_options"]
    assert options.credential is None
    assert options.secret_resolver is appconfig._defer_secret


def test_installed_provider_returns_the_placeholder_without_a_key_vault_call():
    provider = SecretProvider(secret_resolver=appconfig._defer_secret)
    value = provider.resolve_keyvault_reference(
        SecretReferenceConfigurationSetting(key="OAUTH_AZURE_AD_CLIENT_SECRET", secret_id=FOREIGN)
    )
    assert isinstance(value, appconfig._DeferredSecret)
    assert value.source_id == FOREIGN
    assert provider._secret_clients == {}


class FakeSecretClient:
    calls: list[tuple[str, str]] = []
    denied: set[str] = set()

    def __init__(self, vault_url, credential):
        self.vault_url = vault_url

    def get_secret(self, name, version=None):
        FakeSecretClient.calls.append((self.vault_url, name))
        if name in FakeSecretClient.denied:
            raise HttpResponseError(message="Forbidden")
        return types.SimpleNamespace(value=f"value-of-{name}")


def reader(monkeypatch, values):
    monkeypatch.delenv("allow_environment_variables", raising=False)
    monkeypatch.setattr(appconfig, "SecretClient", FakeSecretClient)
    FakeSecretClient.calls = []
    FakeSecretClient.denied = {"UI-OAUTH-CLIENT-SECRET"}
    client = object.__new__(AppConfigClient)
    client.client = values
    client.credential = object()
    retry = AppConfigClient.get_config_with_retry.retry_with(wait=wait_none())
    client.get_config_with_retry = types.MethodType(retry, client)
    return client


def test_only_the_read_reference_is_resolved_and_cached(monkeypatch):
    config = reader(monkeypatch, {
        "AUDIT_HMAC_KEY": appconfig._defer_secret(OWN),
        "OAUTH_AZURE_AD_CLIENT_SECRET": appconfig._defer_secret(FOREIGN),
        "PLAIN": "text",
    })
    assert config.get("PLAIN") == "text"
    assert FakeSecretClient.calls == []
    assert config.get("AUDIT_HMAC_KEY") == "value-of-AUDIT-HMAC-KEY"
    assert config.get("AUDIT_HMAC_KEY") == "value-of-AUDIT-HMAC-KEY"
    assert FakeSecretClient.calls == [("https://kv-fixture.vault.azure.net", "AUDIT-HMAC-KEY")]


def test_denied_reference_retries_and_propagates_without_sensitive_logs(monkeypatch, caplog):
    key = "SYNTHETIC_PRIVATE_CONFIG_KEY"
    secret_value = "synthetic-private-secret-value"
    private_detail = "synthetic-private-error-detail"
    failure = HttpResponseError(message=f"{private_detail}: {key} {FOREIGN} {secret_value}")
    config = reader(monkeypatch, {key: appconfig._defer_secret(FOREIGN)})
    calls = []

    def denied(self, name, version=None):
        calls.append(name)
        raise failure

    monkeypatch.setattr(FakeSecretClient, "get_secret", denied)
    with caplog.at_level(logging.DEBUG), pytest.raises(HttpResponseError) as raised:
        config.get(key, default="fallback", allow_none=True)

    assert raised.value is failure
    assert len(calls) == 5
    assert config._secret_cache == {}
    resolution_warnings = [record for record in caplog.records if "Key Vault reference" in record.message]
    assert len(resolution_warnings) == 5
    assert all(record.message == (
        "Key Vault reference for App Configuration could not be resolved (HttpResponseError)."
    ) for record in resolution_warnings)
    assert sum("retrying" in record.message for record in caplog.records) == 4
    for sensitive in (key, secret_value, private_detail, FOREIGN, "UI-OAUTH-CLIENT-SECRET"):
        assert sensitive not in caplog.text
        assert all(sensitive not in repr(record.args) for record in caplog.records)
    assert all(record.exc_info is None and record.stack_info is None for record in caplog.records)


def test_transient_reference_failure_recovers_and_caches_without_sensitive_logs(monkeypatch, caplog):
    key = "SYNTHETIC_PRIVATE_CONFIG_KEY"
    secret_value = "synthetic-private-secret-value"
    config = reader(monkeypatch, {key: appconfig._defer_secret(OWN)})
    calls = []

    def transient(self, name, version=None):
        calls.append(name)
        if len(calls) == 1:
            raise HttpResponseError(message=f"{key} {OWN} {secret_value}")
        return types.SimpleNamespace(value=secret_value)

    monkeypatch.setattr(FakeSecretClient, "get_secret", transient)
    with caplog.at_level(logging.DEBUG):
        assert config.get(key) == secret_value
        assert config.get(key) == secret_value

    assert len(calls) == 2
    assert "could not be resolved (HttpResponseError)" in caplog.text
    assert "retrying" in caplog.text
    for sensitive in (key, secret_value, OWN, "AUDIT-HMAC-KEY"):
        assert sensitive not in caplog.text
