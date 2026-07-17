"""Compatibility shim: eunoia_context_engine → ai_context_builder (EXE-017).

This module exists so that ``import eunoia_context_engine`` continues to work
as the canonical distribution package transitions to the ``eunoia_context_engine``
name.  No separate distribution package is published; both names are installed
from ``ai-context-builder``.

Attribute access falls through to the canonical package via ``__getattr__``,
so ``eunoia_context_engine.X`` resolves to ``ai_context_builder.X`` for any
top-level attribute.  For sub-package imports use ``ai_context_builder.*``
directly.
"""

from __future__ import annotations

import ai_context_builder

__version__ = ai_context_builder.__version__
__author__ = ai_context_builder.__author__


def __getattr__(name: str) -> object:
    return getattr(ai_context_builder, name)
