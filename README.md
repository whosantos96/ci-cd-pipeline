# CI/CD Pipeline

A delivery pipeline for a small synthetic shipping quotation service. GitHub Actions and Jenkins run the same build, smoke-test and packaging commands against the same Dockerfile.

## Local run

Use Python 3.12. The application and HTTP tests use the standard library.

```sh
python -m unittest -v
python app.py
curl 'http://127.0.0.1:8080/quote?zone=local&grams=1001'
```

In the example the response price is 750 cents. Stop the service before running a second copy on the same port.

## Container pipeline

```sh
python pipeline.py build
python pipeline.py smoke
python pipeline.py package
```

The smoke stage publishes the application on a random loopback port, verifies readiness and a real quote, and then removes the test container. The package stage exports the tested image and a SHA-256 checksum to out/.

GitHub Actions verifies pull requests and publishes an image archive as a workflow artifact on main, version-tag runs and manual runs. Use a Jenkins Multibranch Pipeline with a Linux agent labelled docker-python and a local Docker engine. Jenkins tests all discovered branches and archives successful main builds. Run untrusted pull requests in isolated runners, and give trusted Jenkins builds a dedicated Docker agent.

Download and extract the artifact, then run `sha256sum -c shipping-demo.sha256` and `docker load -i shipping-demo.tar` from the extracted directory. The artifact is ready for promotion by an operator. No deployment credentials are required.
