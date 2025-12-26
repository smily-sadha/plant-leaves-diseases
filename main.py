import os
from flask import Flask, request, render_template, jsonify
import numpy as np
from werkzeug.utils import secure_filename
import openai

app = Flask(__name__)

# Set your OpenAI API key
openai.api_key = 'your-api-key-here'  # Replace with your actual OpenAI API key

# Placeholder for model and class names
class_names = ['Healthy', 'Disease 1', 'Disease 2']  # Update with your actual class names

# Ensure this folder exists
UPLOAD_FOLDER = 'static/uploads'
if not os.path.exists(UPLOAD_FOLDER):
    os.makedirs(UPLOAD_FOLDER)

app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER

def placeholder_predict(image_path):
    # This function returns a random prediction
    return np.random.choice(class_names), np.random.random()

def generate_chatbot_response(user_query, prediction):
    """Simple rule-based response generation, enhancing with GPT-3"""
    # Simple disease-based rule-based answers
    disease_responses = {
        'Healthy': "Your plant is healthy! No action is needed.",
        'Disease 1': "For Disease 1, it is recommended to use fungicides like X. Make sure to remove affected leaves.",
        'Disease 2': "For Disease 2, try a pesticide like Y and ensure proper spacing between plants."
    }

    # If the disease is recognized, return a rule-based response
    if prediction in disease_responses:
        return disease_responses[prediction]

    # Otherwise, use GPT-3 to provide a more detailed answer
    try:
        prompt = f"The plant disease prediction is '{prediction}'. Answer the following question about plant care:\n\nQuestion: {user_query}"
        response = openai.Completion.create(
            engine="text-davinci-003",  # You can use other models like "gpt-3.5-turbo" or "gpt-4" if available
            prompt=prompt,  # Send the prediction and user query to the model
            max_tokens=150,
            temperature=0.7
        )
        return response.choices[0].text.strip()
    except Exception as e:
        return f"Error generating response: {str(e)}"

@app.route('/', methods=['GET'])
def index():
    return render_template('index.html')

@app.route('/predict', methods=['POST'])
def predict():
    if 'file' not in request.files:
        return jsonify({'error': 'No file part in the request'}), 400
    
    file = request.files['file']
    
    if file.filename == '':
        return jsonify({'error': 'No file selected for uploading'}), 400
    
    if file:
        filename = secure_filename(file.filename)
        file_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(file_path)
        
        try:
            # Use placeholder prediction function
            predicted_class, confidence = placeholder_predict(file_path)
            
            return render_template('index.html', 
                                   prediction=predicted_class, 
                                   confidence=confidence,
                                   img_path=file_path)
        
        except Exception as e:
            return jsonify({'error': str(e)}), 500

@app.route('/ask', methods=['POST'])
def ask():
    user_query = request.form.get('query')
    prediction = request.form.get('prediction')  # Get prediction from the form
    
    # Generate response from the chatbot
    response = generate_chatbot_response(user_query, prediction)

    return render_template('index.html', answer=response, query=user_query, prediction=prediction)

if __name__ == '__main__':
    app.run(debug=True)
