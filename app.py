from flask import Flask, render_template, request, jsonify
from placement.main_program import Main

app = Flask(__name__)

@app.route("/")
def index():
    return render_template('Startseite.html')

@app.route("/meta_info")
def meta_info(): 
    return render_template("Meta_info.html")

@app.route("/chiplets", methods= ['GET'])
def chiplets():
    return render_template('Chiplets.html')
    

@app.route("/send_chiplets", methods=['POST'])
def get_chiplets():
    data = request.get_json()
    print("Empfangen:", data)
    Main.chiplets_dict = data["chiplets"]
    
    print(data)
    
    return jsonify({"status":"ok"})


@app.route("/send_connections", methods=['POST'])
def get_connections():
    data = request.get_json()
    print("Empfangen:", data)
    Main.connections_dict = data["connections"]
    print(data)


    Main.pipeline()

    return jsonify({"status":"ok"})


@app.route("/send_meta_info", methods=['POST'])
def get_meta_info():
    data = request.get_json()
    print("Empfangen:", data)
    Main.meta_info_dict = data["meta_info"][0]
    print(data)

    Main.pipeline()

    return jsonify({"status":"ok"})


@app.route("/Verbindungen")
def verbindungen(): 
    return render_template("Verbindungen.html")

@app.route("/output")
def show_output():
    return render_template("output.html")