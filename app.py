from flask import Flask, render_template, request, jsonify, send_file
from calculator import assess
from report import make_report

app=Flask(__name__)
app.config['MAX_CONTENT_LENGTH']=16384

@app.after_request
def headers(response):
    response.headers['Cache-Control']='no-store'
    response.headers['X-Content-Type-Options']='nosniff'
    response.headers['Referrer-Policy']='no-referrer'
    response.headers['X-Frame-Options']='DENY'
    response.headers['Content-Security-Policy']="default-src 'self'; style-src 'self'; script-src 'self'; img-src 'self' data:; base-uri 'none'; frame-ancestors 'none'"
    return response

@app.get('/')
def index(): return render_template('index.html')

@app.get('/health')
def health(): return jsonify(status='ok')

@app.post('/api/assessment')
def assessment():
    try: return jsonify(assess(request.get_json(silent=True)))
    except ValueError as e: return jsonify(error=str(e)),400

@app.post('/api/report')
def report():
    try: result=assess(request.get_json(silent=True))
    except ValueError as e: return jsonify(error=str(e)),400
    return send_file(make_report(result),mimetype='application/pdf',as_attachment=True,download_name='NutriMetrics_Report.pdf')

if __name__=='__main__': app.run(host='127.0.0.1',port=5000)
