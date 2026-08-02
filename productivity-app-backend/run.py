#!/usr/bin/env python
"""
Application entry point
"""
from app import create_app

app = create_app()

if __name__ == '__main__':
    app.run(port=5555, debug=True)