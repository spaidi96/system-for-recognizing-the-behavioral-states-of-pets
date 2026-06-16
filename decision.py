class DecisionModule:
    COMMAND_MAP = {
        'angry':   'BACK_OFF',
        'happy':   'ACTIVATE_LASER',
        'relax': 'IDLE',
        'sad':     'APPROACH',
    }

    COMMAND_DESCRIPTIONS = {
        'BACK_OFF':        'Відступити від тварини',
        'ACTIVATE_LASER':  'Активувати лазер для гри',
        'IDLE':            'Режим очікування',
        'APPROACH':        'Наблизитись до тварини',
    }

    STATE_COLORS = {
        'angry':   '#FF3232',
        'happy':   '#32FF32',
        'relax': '#32C8FF',
        'sad':     '#C832FF',
    }

    def __init__(self, confidence_threshold: float = 0.3, stable_threshold: int = 3):
        self.current_state   = None
        self.current_command = None
        self.confidence      = 0.0
        self.confidence_threshold = confidence_threshold
        self.stable_threshold     = stable_threshold
        self._pending_state = None
        self._pending_count = 0

    def update(self, state: str, confidence: float):
        """Оновлення стану з механізмом стабілізації."""
        if confidence < self.confidence_threshold:
            return

        if state == self._pending_state:
            self._pending_count += 1
        else:
            self._pending_state = state
            self._pending_count = 1

        if self._pending_count >= self.stable_threshold:
            self.current_state   = state
            self.current_command = self.COMMAND_MAP.get(state, 'IDLE')
            self.confidence      = confidence

    def reset(self):
        """Скидання стану при зміні джерела відео."""
        self.current_state   = None
        self.current_command = None
        self.confidence      = 0.0
        self._pending_state  = None
        self._pending_count  = 0

    def get_decision(self) -> dict:
        return {
            'state':       self.current_state,
            'command':     self.current_command,
            'description': self.COMMAND_DESCRIPTIONS.get(self.current_command, ''),
            'confidence':  round(self.confidence, 3),
            'color':       self.STATE_COLORS.get(self.current_state, '#FFFFFF'),
        }
