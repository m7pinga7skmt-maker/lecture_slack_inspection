"""Bedrock判定モードのテスト。実物のBedrockは呼ばない。"""

from unittest.mock import MagicMock

from app_inspect.services.violation_detector import ViolationDetector


def _tool_response(payload):
    return {
        "output": {
            "message": {
                "content": [{"toolUse": {"input": payload}}]
            }
        }
    }


def _text_response(text):
    return {
        "output": {
            "message": {
                "content": [{"text": text}]
            }
        }
    }


def _detector(client, mode="bedrock"):
    return ViolationDetector(
        None,
        "us.amazon.nova-lite-v1:0",
        detection_mode=mode,
        bedrock_client=client,
    )


def test_bedrock_safe():
    client = MagicMock()
    client.converse.return_value = _tool_response(
        {"decision": "safe", "candidates": ["11-xiii"], "reason": "問題なし"}
    )
    result = _detector(client).detect("こんにちは")
    assert result.is_violation is False
    assert result.method == "Bedrock"


def test_bedrock_translate_strips_markers():
    client = MagicMock()
    client.converse.side_effect = [
        _text_response("<<<POST>>>\nHello\n<<<END>>>"),
        _tool_response(
            {"decision": "safe", "candidates": ["11-xiii"], "reason": "問題なし"}
        ),
    ]
    result = _detector(client, mode="bedrock_translate").detect("こんにちは")
    assert result.is_violation is False
    assert result.method == "BedrockTranslate"


def test_bedrock_retry_once():
    client = MagicMock()
    client.converse.side_effect = [
        RuntimeError("一時的な失敗"),
        _tool_response(
            {"decision": "safe", "candidates": ["11-xiii"], "reason": "問題なし"}
        ),
    ]
    result = _detector(client).detect("こんにちは")
    assert result.is_violation is False
    assert client.converse.call_count == 2
