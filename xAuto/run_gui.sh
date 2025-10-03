#!/bin/bash
cd "$(dirname "$0")"
source venv/bin/activate
python -m gui.main_app
