# -*- coding: utf-8 -*-
"""Шляхи до ресурсів — однаково працюють і зі скрипта, і з .exe (PyInstaller).

  resource_base() / resource_path() — упаковані ресурси (лише читання):
      шрифт, звуки, стартова база. У .exe це тимчасова папка розпакування
      (_MEIPASS) або папка поряд з .exe.
  app_dir() / writable_path() — папка для ЗАПИСУ (поряд з .exe або зі скриптом):
      сюди гра пише games_data.json (вивчені ігри), щоб вони зберігались.
"""

import os
import sys

FROZEN = getattr(sys, "frozen", False)


def resource_base():
    if FROZEN:
        return getattr(sys, "_MEIPASS", os.path.dirname(sys.executable))
    return os.path.dirname(os.path.abspath(__file__))


def app_dir():
    if FROZEN:
        return os.path.dirname(sys.executable)
    return os.path.dirname(os.path.abspath(__file__))


def resource_path(name):
    return os.path.join(resource_base(), name)


def writable_path(name):
    return os.path.join(app_dir(), name)
