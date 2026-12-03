import os
from pathlib import Path

from agents.realtime import RealtimeAgent, realtime_handoff

from guardrails import promise_guardrail
from tools import (book_appointment, cancel_appointment, check_availability,
                   lookup_balance, send_booking_link, transfer_to_human)

INSTRUCTIONS = os.getenv("INSTRUCTIONS", "m1_generic")

MODEL_SETTINGS = {
    "model_name": "gpt-realtime-2.1",
    "voice": "ash",
    "turn_detection": {"type": "semantic_vad", "eagerness": "low", "interrupt_response": True},
}


def load(name):
    return Path(__file__).parent.joinpath(f"instructions/{name}.md").read_text()


def get_starting_agent():
    billing = RealtimeAgent(
        name="Sunshine Billing",
        instructions=load("m3_billing"),
        tools=[lookup_balance, transfer_to_human],
        output_guardrails=[promise_guardrail],
    )
    return RealtimeAgent(
        name="Sunshine Scheduler",
        instructions=load(INSTRUCTIONS),
        tools=[check_availability, book_appointment, cancel_appointment,
               send_booking_link, transfer_to_human],
        handoffs=[realtime_handoff(
            billing, tool_description_override="Send billing questions to billing.")],
        output_guardrails=[promise_guardrail],
    )
