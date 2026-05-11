import json
import subprocess
import time

def load_config():
    with open('/opt/iptv-engine/config/config.json', 'r') as f:
        return json.load(f)

def start_stream(stream):
    input_url = stream['input'][0]
    output_urls = stream['output']
    
    # Construcción del comando FFmpeg básico para Remuxing (sin transcodificar para ahorrar CPU)
    # Si la entrada tiene #pnr=X, extraemos el programa
    cmd = ["ffmpeg", "-hide_banner", "-loglevel", "error"]
    
    # Manejo de PNR (Program Number) para MPTS
    if "#pnr=" in input_url:
        base_url, pnr = input_url.split("#pnr=")
        cmd += ["-i", base_url, "-map", f"0:p:{pnr}"]
    else:
        cmd += ["-i", input_url, "-map", "0"]

    # Salida para cada destino (UDP/HTTP)
    for out in output_urls:
        if out.startswith("udp://"):
            # Optimización para Multicast en red local
            cmd += ["-f", "mpegts", f"{out}?pkt_size=1316&bitrate=5000000"]
        elif out.startswith("http://"):
            # Para monitoreo local
            cmd += ["-f", "mpegts", out]

    print(f"Arrancando canal: {stream['name']}")
    return subprocess.Popen(cmd)

if __name__ == "__main__":
    config = load_config()
    processes = []
    
    for stream in config['make_stream']:
        if stream.get('enable'):
            p = start_stream(stream)
            processes.append(p)
    
    try:
        while True:
            time.sleep(10) # Mantener vivo el script
    except KeyboardInterrupt:
        for p in processes:
            p.terminate()
