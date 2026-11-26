import os
from db import db
from config import app
import routes

if __name__ =="__main__":
    with app.app_context():
        db.create_all()

    debug = os.environ.get('FLASK_DEBUG') == '1'
    app.run(debug=debug)
