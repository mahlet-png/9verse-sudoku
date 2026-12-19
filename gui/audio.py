"""Lightweight UI sound helpers."""

import os

import pygame


_AUDIO_DIR = os.path.normpath(
    os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "audio"))
_click_sound = None


def play_click():
    """Play the button click sound, safely ignoring unavailable audio."""
    global _click_sound

    try:
        if pygame.mixer.get_init() is None:
            pygame.mixer.init()

        if _click_sound is None:
            path = os.path.join(_AUDIO_DIR, "click.mp3")
            if not os.path.isfile(path):
                return
            _click_sound = pygame.mixer.Sound(path)

        _click_sound.play()
    except (AttributeError, pygame.error, OSError):
        pass
