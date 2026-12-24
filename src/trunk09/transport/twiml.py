"""XML-escaped TwiML builders for Twilio ConversationRelay and zero-cost rejections."""

from __future__ import annotations

from trunk09.config import AppSettings


def _xml_escape(data: str) -> str:
    """Escape XML character data without importing stdlib xml parsers."""
    return data.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def _xml_quoteattr(data: str) -> str:
    """Escape and quote an XML attribute value (mirrors xml.sax.saxutils.quoteattr)."""
    escaped = (
        _xml_escape(data)
        .replace("\n", "&#10;")
        .replace("\r", "&#13;")
        .replace("\t", "&#9;")
    )
    if '"' in escaped:
        if "'" in escaped:
            return '"' + escaped.replace('"', "&quot;") + '"'
        return "'" + escaped + "'"
    return '"' + escaped + '"'


def build_static_say_twiml(message: str, *, language: str = "en-IN") -> str:
    """Return polite zero-AI-cost TwiML <Say> + <Hangup/> XML."""
    safe_msg = _xml_escape(message)
    safe_lang = _xml_quoteattr(language)
    return (
        '<?xml version="1.0" encoding="UTF-8"?>'
        f"<Response><Say language={safe_lang}>{safe_msg}</Say><Hangup/></Response>"
    )


def build_conversation_relay_twiml(
    settings: AppSettings,
    *,
    auth_jwt: str,
    call_sid_hash: str,
) -> str:
    """Build `<Connect><ConversationRelay>` TwiML with single-use JWT & ElevenLabs v4 defaults."""
    base = settings.public_base_url.rstrip("/")
    ws_base = base.replace("https://", "wss://", 1)
    action_url = _xml_quoteattr(f"{base}/call-ended")
    ws_url = _xml_quoteattr(f"{ws_base}/ws/relay")
    voice_en = _xml_quoteattr(settings.twilio_voice_en_in)
    voice_hi = _xml_quoteattr(settings.twilio_voice_hi_in)
    norm = _xml_quoteattr(settings.elevenlabs_text_normalization)
    min_silence = _xml_quoteattr(str(settings.relay_turn_min_silence_ms))
    eot = _xml_quoteattr(str(settings.relay_eot_threshold))
    speech_timeout = _xml_quoteattr(str(settings.relay_speech_timeout_ms))
    jwt_attr = _xml_quoteattr(auth_jwt)
    call_hash_attr = _xml_quoteattr(call_sid_hash)
    return (
        '<?xml version="1.0" encoding="UTF-8"?>'
        "<Response>"
        f"<Connect action={action_url}>"
        "<ConversationRelay "
        f"url={ws_url} "
        'transcriptionProvider="Deepgram" '
        'speechModel="nova-3-general" '
        'transcriptionLanguage="multi" '
        'ttsProvider="ElevenLabs" '
        f"voice={voice_en} "
        f"elevenlabsTextNormalization={norm} "
        'dtmfDetection="true" '
        'interruptible="true" '
        'echoPromptFiltering="true" '
        'ignoreBackchannel="true" '
        'applicationReconnect="true" '
        'turnDetection="true" '
        f"turnMinSilence={min_silence} "
        f"eotThreshold={eot} "
        f"speechTimeout={speech_timeout}>"
        f'<Language code="en-IN" ttsProvider="ElevenLabs" voice={voice_en} '
        'transcriptionProvider="Deepgram" speechModel="nova-3-general" />'
        f'<Language code="hi-IN" ttsProvider="ElevenLabs" voice={voice_hi} '
        'transcriptionProvider="Deepgram" speechModel="nova-3-general" />'
        f'<Parameter name="auth_jwt" value={jwt_attr} />'
        f'<Parameter name="call_sid_hash" value={call_hash_attr} />'
        "</ConversationRelay>"
        "</Connect>"
        "</Response>"
    )

