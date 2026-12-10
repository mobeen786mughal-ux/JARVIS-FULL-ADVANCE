# guide.py - Nayi cheez ka guide
def get_guide(thing):
    guides = {
        "drone": "DRONE BANANE KA GUIDE:\n1. Parts: Motor x4, Flight Controller, Battery, Frame\n2. Cost: Approx 15,000 - 25,000 PKR\n3. Pehle Frame jodo, phir Motor lagao, phir Code dalo",
        "robot": "ROBOT BANANE KA GUIDE:\n1. Parts: Arduino, Servo Motor, Sensor\n2. Cost: 8,000 - 12,000 PKR\n3. Pehle Body, phir Wiring, phir Code",
    }
    for key in guides:
        if key in thing.lower():
            return guides[key]
    return f"{thing} ka guide main dhoond raha hun Sir, thodi der me bata dunga."
