# Runs once in the VM before the programs are used.
mkdir -p ~/work/in ~/work/out
python3 /opt/papers.py ~/work/in /opt/material
mv ~/squashfs-root ~/program
if command -v openssl > /dev/null; then # a certificate that nobody knows, as anybody can make one
  openssl req -x509 -newkey rsa:3072 -nodes -days 3650 -subj "/CN=Robot 12/O=Tin Robot Repair" -keyout ~/key.pem -out ~/cert.pem 2> /dev/null
  openssl pkcs12 -export -inkey ~/key.pem -in ~/cert.pem -name "Robot 12" -passout pass:one-drop -out ~/work/in/robot-12.p12
fi
