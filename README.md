# NutriMetrics | Story Rank

A responsive anthropometric and nutritional screening calculator. Built with Python, Flask, HTML, CSS, JavaScript and ReportLab. No database, AI service or API key is required.

## Features
- Adult BMI, ponderal index, reference weight and optional frame ratio.
- Waist circumference, WHtR, WHR, BRI, ABSI, conicity, AVI and WWI.
- RFM, Deurenberg, BAI, estimated FM, FFM, FMI and FFMI.
- Weight change, BAPEN MUST score, optional arm, calf and neck measurements.
- Mifflin-St Jeor resting energy and approximate total daily expenditure.
- Individual interpretation, formula and reference for every result; integrated screening summary; downloadable multipage PDF.
- Fictional demo, input validation, responsive layout and server-side recalculation for PDF consistency.

## Application Preview

<p align="center">
  <img src="docs/images/nutrimetricsWEB.png"
       alt="NutriMetrics Web Application"
       width="100%">
</p>

<p align="center">
  <em>NutriMetrics — Anthropometric and Nutritional Risk Assessment Dashboard</em>
</p>

## PDF Report Preview

<p align="center">
  <img src="docs/images/PDFreport.png"
       alt="NutriMetrics PDF report"
       width="100%">
</p>

<p align="center">
  <em>NutriMetrics — Anthropometric and Nutritional Risk Assessment Report</em>
</p>

## Quick start
1. Install Python 3.12 and the Python development workload through Visual Studio Installer. Install Git if needed.
2. Extract the archive. In Visual Studio choose **File > Open > Folder** and select the `nutrimetrics` directory. Alternatively create a Python project from existing code and set `app.py` as the startup file.
3. Open a PowerShell terminal in the project directory (View > Terminal) and run:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe app.py
```

4. Open http://127.0.0.1:5000. Click **Load demo**, then **Calculate assessment**, then **Download PDF**. Stop the server with Ctrl+C. If port 5000 is in use, run `.\.venv\Scripts\python.exe -m flask --app app run --port 5001`.

For IDE debugging, select the `.venv` interpreter and `app.py` as startup file if using a Python project. The terminal method does not require a `.sln` or `.pyproj` file. Gunicorn is for Linux deployment, not Windows execution.


## Deploy on Render
Free access
https://nutrimetrics-t6a6.onrender.com/

If you customized this website, follow these steps below to deploy your service:

Option A: Dashboard > New > Blueprint, connect the GitHub repository and review the included `render.yaml` before applying. Option B: New > Web Service, connect the repository and branch `main`, use Python runtime, project root (blank if repository root), and these commands:

| Setting | Value |
|---|---|
| Build | `pip install -r requirements.txt` |
| Start | `gunicorn --bind 0.0.0.0:$PORT app:app` |
| Health check | `/health` |
| Python | `.python-version` (3.12.10) |

Select an available instance plan; the Blueprint requests free, which can have cold starts and limits. Review current pricing. No environment secrets are needed. After deployment, open the Render-assigned HTTPS URL, verify `/health` returns `{"status":"ok"}`, and repeat the demo/PDF workflow. Actual URL is assigned by Render; none is preconfigured. Git pushes can trigger automatic redeployment if enabled.

Official guides: [Render Flask](https://render.com/docs/deploy-flask), [Python version](https://render.com/docs/python-version), [Visual Studio Python](https://learn.microsoft.com/en-us/visualstudio/python/managing-python-projects-in-visual-studio).

## API and tests
`GET /` serves the interface; `GET /health` returns status. `POST /api/assessment` returns JSON; `POST /api/report` returns a PDF. Both POST endpoints use the same validation and calculation logic and return HTTP 400 for invalid input. JSON example:

```json
{"age":32,"sex":"female","weight":75,"height":165,"waist":92,"hip":105,"previous":75,"loss":"no","acute":"no","excluded":"no","activity":"1.2"}
```

Run `.\.venv\Scripts\python.exe -m unittest discover -s tests -v` on Windows or `python -m unittest discover -s tests -v` in an activated environment. For the fictional example, BMI is 27.55, WHtR 0.558, WHR 0.876, RFM 40.1% and MUST 0.

## Clinical scope and privacy
Educational prototype for adults ages 20–78 (an intentionally conservative demo scope, not a universal guideline age limit). General WHO BMI and European-origin waist cutoffs are not universally appropriate; Mexican short-stature criteria and ethnicity-specific alternatives are not implemented. NICE WHtR classification is limited to BMI <35. MUST is a screening score, not diagnosis; unknown inputs are not assumed to be negative. Optional circumferences and newer indices do not receive invented risk categories. Numerical plausibility does not guarantee validity of an equation for an individual. RFM and other body fat equations can differ because of population and measurement protocol. The app does not prescribe a diet or estimate disease probability. Clinical validation and professional/regulatory review are required before clinical use.

The server receives measurements in POST bodies and returns results without a database or application-level persistence. Hosting infrastructure may retain request metadata; no claim of regulatory compliance is made. Use fictional data or anonymous labels, HTTPS, and appropriate privacy controls before processing real patient information. Downloaded PDFs may contain sensitive data. Dependencies use compatible version ranges; pin and audit resolved versions before production.

## Scientific references
- [WHO: Waist circumference and waist–hip ratio (2011)](https://www.who.int/publications/i/item/9789241501491).
- [NICE NG246: identifying and assessing central adiposity](https://www.nice.org.uk/guidance/ng246/chapter/Identifying-and-assessing-overweight-obesity-and-central-adiposity).
- [BAPEN MUST calculator and toolkit](https://www.bapen.org.uk/must-and-self-screening/must-calculator/).
- [Woolcott & Bergman (2018), RFM](https://doi.org/10.1038/s41598-018-29362-1).
- Deurenberg et al. (1991), body mass index as a measure of body fatness, British Journal of Nutrition.
- Bergman et al. (2011), A better index of body adiposity, Obesity.
- Thomas et al. (2013), relationships between body roundness, body fat and visceral adipose tissue, Obesity.
- Krakauer & Krakauer (2012), A new body shape index predicts mortality hazard independently of BMI, PLOS ONE.
- Valdez (1991), A simple model-based index of abdominal adiposity, Journal of Clinical Epidemiology.
- Guerrero-Romero & Rodríguez-Morán (2003), abdominal volume index, Archives of Medical Research.
- Park et al. (2018), weight-adjusted waist index, Scientific Reports.
- [Mifflin et al. (1990), resting energy expenditure](https://doi.org/10.1093/ajcn/51.2.241).
