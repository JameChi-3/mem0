import os

DEBUG = os.environ.get("MEM0_MY_DEBUG", "").lower() in ["on", "1"]


def debug_print(msg):
    if DEBUG:
        print(msg)
