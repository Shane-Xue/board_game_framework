def update_ai_settings(self, settings):
    """Update AI settings using unified AI configuration system."""
    if not self.game_engine:
        return

    # Apply AI settings for player 1
    if settings.get('player1', {}).get('enabled', False):
        if 'type' in settings['player1']:
            ai_type = settings['player1']['type']
            depth = settings['player1'].get('depth', 3)

            ai = self.create_ai(Player.PLAYER1, ai_type, depth, 'P1')
            if ai:
                self.game_engine.register_ai(Player.PLAYER1, ai)
                print(f"[Main Window] Player 1 AI updated: {ai.name}")

    # Apply AI settings for player 2
    if settings.get('player2', {}).get('enabled', False):
        if 'type' in settings['player2']:
            ai_type = settings['player2']['type']
            depth = settings['player2'].get('depth', 3)

            ai = self.create_ai(Player.PLAYER2, ai_type, depth, 'P2')
            if ai:
                self.game_engine.register_ai(Player.PLAYER2, ai)
                print(f"[Main Window] Player 2 AI updated: {ai.name}")

    # Update control panel display
    if hasattr(self, 'control_panel'):
        self.control_panel.update_ai_display(settings)