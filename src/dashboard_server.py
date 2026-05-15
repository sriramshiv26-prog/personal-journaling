"""Dashboard server — Run the web dashboard with REST API

Usage:
    python src/dashboard_server.py                     # Run on localhost:5000
    python src/dashboard_server.py --port 8000        # Custom port
    python src/dashboard_server.py --host 0.0.0.0     # External access
"""

import logging
from flask import Flask, send_file
from pathlib import Path
from src.main import PersonalJournalingSystem
from src.dashboard_api import DashboardAPI
import argparse
import sys

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


def create_app():
    """Create and configure Flask app with dashboard API"""
    try:
        # Initialize journaling system
        system = PersonalJournalingSystem()
        logger.info("PersonalJournalingSystem initialized")

        # Create dashboard API
        dashboard = DashboardAPI(system)
        app = dashboard.app

        # Add static files route for dashboard HTML
        dashboard_html = Path(__file__).parent.parent / 'dashboard.html'

        @app.route('/', methods=['GET'])
        @app.route('/dashboard', methods=['GET'])
        def serve_dashboard():
            """Serve the dashboard HTML"""
            if dashboard_html.exists():
                return send_file(str(dashboard_html), mimetype='text/html')
            else:
                return {'error': 'Dashboard HTML not found'}, 404

        logger.info("Dashboard routes registered")
        return app

    except Exception as e:
        logger.error(f"Failed to create app: {e}")
        raise


def main():
    """Main entry point"""
    parser = argparse.ArgumentParser(description='Run Personal Journaling Dashboard')
    parser.add_argument('--host', default='127.0.0.1', help='Host to bind to (default: localhost)')
    parser.add_argument('--port', type=int, default=5000, help='Port to run on (default: 5000)')
    parser.add_argument('--debug', action='store_true', help='Enable debug mode')
    args = parser.parse_args()

    try:
        app = create_app()
        logger.info(f"Starting dashboard on http://{args.host}:{args.port}")
        logger.info(f"Open http://{args.host}:{args.port}/dashboard in your browser")
        app.run(host=args.host, port=args.port, debug=args.debug)
    except Exception as e:
        logger.error(f"Failed to start dashboard: {e}")
        sys.exit(1)


if __name__ == '__main__':
    main()
