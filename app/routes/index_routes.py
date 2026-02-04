from flask import Blueprint, render_template,url_for

index_bp = Blueprint('index_bp', __name__)

@index_bp.route('/')
def home():
    images_cards=[
        {'image_url':url_for('static', filename='images/med2.jpg'), 'title': 'Card 1', 'description': 'Description for Card 1'},
        {'image_url':url_for('static', filename='images/med3.jpg'), 'title': 'Card 1', 'description': 'Description for Card 1'},
        {'image_url':url_for('static', filename='images/med4.jpg'), 'title': 'Card 1', 'description': 'Description for Card 1'},
        {'image_url':url_for('static', filename='images/med5.jpg'), 'title': 'Card 1', 'description': 'Description for Card 1'}
    
    ]
    return render_template('index.html',image_cards=images_cards)
    