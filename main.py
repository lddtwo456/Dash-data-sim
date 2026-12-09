import can
import cantools
import time
import random

def build_defaults(db):
    defaults = {}
    for message in db.messages:
        signals = {}
        for signal in message.signals:
            if signal.initial is not None:
                signals[signal.name] = signal.initial
            elif signal.minimum is not None and signal.minimum > 0:
                signals[signal.name] = signal.minimum
            else:
                signals[signal.name] = 0
        defaults[message.name] = signals
    return defaults

def send_messages(bus, db, defaults: dict, messages: dict):
    for message_name, signals in messages.items():
        message = db.get_message_by_name(message_name)
        data = message.encode({**defaults[message_name], **signals})
        can_message = can.Message(arbitration_id=message.frame_id, data=data, is_extended_id=False)
        bus.send(can_message)

with can.Bus(interface='socketcan', channel='vcan0', bitrate=1000000) as bus:
    sim_rate = 30
    frame_time = 1 / sim_rate
    start_time = time.perf_counter()
    db = cantools.database.load_file('./can.dbc')
    defaults = build_defaults(db)
    rpm = 12625
    rpm_center = rpm

    while True:
        # This loop can contain whatever code generates whatever simulated values you want, reference the CAN specs or the .dbc file to know what signal and message names to use
        rpm += random.randint(-750, 750) + (rpm_center-rpm)*0.1
        
        # Send values
        send_messages(bus, db, defaults, {
            'ECU_360': {
                'RPM': rpm,
            }
        })

        # Keeps the loop running at the specified simulation rate
        elapsed = time.perf_counter() - start_time
        sleep = frame_time - elapsed
        if sleep > 0:
            time.sleep(sleep)

        start_time = time.perf_counter()