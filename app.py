from flask import Flask, render_template, request, redirect, url_for
import pandas as pd
from datetime import datetime

app = Flask(__name__)

# This in-memory list will temporarily store our active patients
patient_queue = []
token_counter = 1

def calculate_wait_time():
    """Calculates wait time using Pandas based on current queue length"""
    if not patient_queue:
        return 0
    try:
        df = pd.read_csv('simulation_data.csv')
        opd_data = df[df['department'] == 'OPD']
        avg_time_per_patient = opd_data['avg_handling_time_mins'].mean()
    except Exception:
        avg_time_per_patient = 10  # Fallback baseline time if CSV reading has an issue
        
    return round(len(patient_queue) * avg_time_per_patient)
@app.route('/')
def patient_view():
    estimated_wait = calculate_wait_time()
    return render_template('index.html', queue=patient_queue, wait_time=estimated_wait)

@app.route('/dashboard')
def staff_dashboard():
    return render_template('dashboard.html', queue=patient_queue)

@app.route('/add_patient', methods=['POST'])
def add_patient():
    global token_counter
    name = request.form.get('name')
    condition = request.form.get('condition')
    is_emergency = 'emergency' in request.form 

    new_patient = {
        'token': token_counter,
        'name': name,
        'condition': condition,
        'priority': is_emergency,
        'arrival_time': datetime.now().strftime('%H:%M')
    }

    if is_emergency:
        # Real-time priority override: insert right at the front!
        patient_queue.insert(0, new_patient)
        trigger_sms_alert(name, "Emergency priority bypass activated.")
    else:
        patient_queue.append(new_patient)
        trigger_sms_alert(name, f"Your token is #{token_counter}.")

    token_counter += 1
    return redirect(url_for('staff_dashboard'))

@app.route('/complete_patient/<int:token>')
def complete_patient(token):
    global patient_queue
    patient_queue = [p for p in patient_queue if p['token'] != token]
    return redirect(url_for('staff_dashboard'))

def trigger_sms_alert(patient_name, message):
    # Simulates Twilio API outbound terminal log
    print(f"\n[TWILIO SMS OUTBOX] To: {patient_name} | Msg: {message}\n")

if __name__ == '__main__':
    app.run(debug=True, port=5000)