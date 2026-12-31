import base64, tempfile, subprocess, pathlib
assert base64.b64decode(base64.b64encode(b"synthetic-value"))==b"synthetic-value"
print("PASS base64 reversible")
# Generate a throwaway self-signed certificate inside a private temporary directory.
# It is trusted ONLY for this local fixture. Never install it in a system trust store.
with tempfile.TemporaryDirectory() as tmp:
    key=str(pathlib.Path(tmp)/"fixture.key")
    cert=str(pathlib.Path(tmp)/"fixture.crt")
    subprocess.run(["openssl","req","-x509","-newkey","rsa:2048","-noenc","-days","2","-subj","/CN=fixture.invalid","-addext","subjectAltName=DNS:fixture.invalid","-keyout",key,"-out",cert],check=True,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
    def verify(host):
        return subprocess.run(["openssl","verify","-CAfile",cert,"-verify_hostname",host,cert],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL).returncode
    assert verify("fixture.invalid")==0
    assert verify("wrong.invalid")!=0
    print("PASS trusted fixture and correct hostname")
    p=subprocess.run(["openssl","x509","-in",cert,"-noout","-checkend","3600"],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
    assert p.returncode==0
    print("PASS wrong hostname rejected and certificate valid for next hour")
print("PASS private temporary files removed")
