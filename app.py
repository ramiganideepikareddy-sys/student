import socket
import qrcode
import csv
import os
from datetime import datetime
from flask import Flask, render_template, request, redirect

app = Flask(__name__)

# ---------- CSV Setup ----------
CSV_FILE = "attendance.csv"
if not os.path.exists(CSV_FILE):
    with open(CSV_FILE, mode='w', newline='', encoding='utf-8') as file:
        writer = csv.writer(file)
        writer.writerow(["Name", "Roll No", "Date", "Time", "Latitude", "Longitude"])

# ---------- Homepage ----------
@app.route('/')
def home():
    records = []
    if os.path.exists(CSV_FILE):
        with open(CSV_FILE, mode='r', encoding='utf-8') as file:
            reader = csv.DictReader(file)
            for row in reader:
                lat = row.get('Latitude', '0') or '0'
                lon = row.get('Longitude', '0') or '0'
                row['MapLink'] = f"https://www.google.com/maps?q={lat},{lon}"
                records.append(row)
    return render_template('index.html', records=records)

# ---------- Mark Attendance ----------
@app.route('/mark', methods=['POST'])
def mark_attendance():
    name = request.form.get('name', 'N/A')
    roll = request.form.get('roll', 'N/A')
    lat = request.form.get('latitude', '0') or '0'
    lon = request.form.get('longitude', '0') or '0'

    now = datetime.now()
    date_str = now.strftime("%Y-%m-%d")
    time_str = now.strftime("%H:%M:%S")

    # Write to CSV safely
    with open(CSV_FILE, mode='a', newline='', encoding='utf-8') as file:
        writer = csv.writer(file)
        writer.writerow([name, roll, date_str, time_str, lat, lon])

    print(f"✅ Attendance marked: {name} ({roll}) at {time_str} [Lat: {lat}, Lon: {lon}]")

    # Redirect to home to show updated table
    return redirect('/')

# ---------- Teacher Dashboard ----------
@app.route('/view')
def view_attendance():
    records = []
    if os.path.exists(CSV_FILE):
        with open(CSV_FILE, mode='r', encoding='utf-8') as file:
            reader = csv.DictReader(file)
            for row in reader:
                lat = row.get('Latitude', '0') or '0'
                lon = row.get('Longitude', '0') or '0'
                row['MapLink'] = f"https://www.google.com/maps?q={lat},{lon}"
                records.append(row)
    return render_template('view.html', records=records)

# ---------- Main Launcher ----------
if __name__ == '__main__':
    # Auto-detect correct IP
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        s.connect(("8.8.8.8", 80))
        local_ip = s.getsockname()[0]
    except:
        local_ip = "127.0.0.1"
    finally:
        s.close()

    link = f"http://{local_ip}:5000"

    # Generate high-resolution QR code
    qr = qrcode.QRCode(
        version=1,
        box_size=10,
        border=4
    )
    qr.add_data(link)
    qr.make(fit=True)
    img = qr.make_image(fill_color="black", back_color="white")
    os.makedirs("static", exist_ok=True)
    img.save("static/qr_code.png")

    print("====================================")
    print("📡  QR Attendance Server Running")
    print(f"🔗  Student Page: {link}")
    print(f"👩‍🏫  Teacher View: {link}/view")
    print("📱  (Both devices must be on SAME Wi-Fi or Hotspot)")
    print("====================================")

    app.run(host='0.0.0.0', port=5000, debug=True)
