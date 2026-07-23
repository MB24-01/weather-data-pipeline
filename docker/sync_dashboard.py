"""Synchronize versioned chart definitions after Superset's idempotent import."""

import json
from pathlib import Path
from uuid import UUID

import yaml

from superset import db
from superset.app import create_app


app = create_app()
charts_dir = Path("/app/docker/dashboard/charts")

with app.app_context():
    from superset.models.slice import Slice

    for chart_file in charts_dir.glob("*.yaml"):
        config = yaml.safe_load(chart_file.read_text())
        chart = db.session.query(Slice).filter_by(uuid=UUID(config["uuid"])).one()
        chart.slice_name = config["slice_name"]
        chart.viz_type = config["viz_type"]
        chart.params = json.dumps(config["params"])

    db.session.commit()

print("Dashboard chart definitions synchronized successfully")
