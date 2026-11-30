from agents.guardrail import GuardrailFunctionOutput, OutputGuardrail

BANNED = ["refund approved", "refund is approved", "waived the fee",
          "i've issued a refund", "you'll get a refund"]


def no_unauthorized_promises(context, agent, output):
    text = output.lower()
    return GuardrailFunctionOutput(
        tripwire_triggered=any(p in text for p in BANNED),
        output_info=None,
    )


promise_guardrail = OutputGuardrail(guardrail_function=no_unauthorized_promises)
