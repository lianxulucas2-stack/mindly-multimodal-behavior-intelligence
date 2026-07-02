from .rule_based import RuleBasedActionRecognizer


def get_action_recognizer() -> RuleBasedActionRecognizer:
    return RuleBasedActionRecognizer()
