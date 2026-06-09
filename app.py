from flask import Flask, render_template, jsonify, request

app = Flask(__name__)

# Game questions database
game_questions = [
    {
        "id": 1,
        "scenario": "Need to store 100GB of static website files",
        "option1": "S3",
        "option2": "EBS",
        "correct": "option1",
        "explanation": "S3 is perfect for static files and much cheaper than EBS for this use case!"
    },
    {
        "id": 2,
        "scenario": "Need a managed relational database",
        "option1": "DynamoDB",
        "option2": "RDS",
        "correct": "option2",
        "explanation": "RDS is for SQL databases. DynamoDB is NoSQL."
    }
]

@app.route('/')
def home():
    return render_template('index.html')

@app.route('/api/question')
def get_question():
    import random
    question = random.choice(game_questions)
    return jsonify(question)

@app.route('/api/check', methods=['POST'])
def check_answer():
    data = request.json
    question_id = data.get('question_id')
    answer = data.get('answer')
    
    question = next(q for q in game_questions if q['id'] == question_id)
    is_correct = question['correct'] == answer
    
    return jsonify({
        'correct': is_correct,
        'explanation': question['explanation']
    })

if __name__ == '__main__':
    app.run(debug=True)