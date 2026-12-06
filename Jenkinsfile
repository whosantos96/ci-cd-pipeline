pipeline {
    agent { label 'docker-python' }
    options {
        skipDefaultCheckout(true)
        disableConcurrentBuilds()
        timeout(time: 15, unit: 'MINUTES')
    }
    stages {
        stage('Checkout') {
            steps {
                checkout scm
                script {
                    def tag = sh(returnStdout: true, script: 'printf %s "$BUILD_TAG" | sha256sum | cut -c1-20').trim()
                    env.IMAGE = "shipping-demo:jenkins-${tag}"
                }
            }
        }
        stage('Test') {
            steps { sh 'python3 -m unittest -v' }
        }
        stage('Build') {
            steps { sh 'python3 pipeline.py build --image "$IMAGE"' }
        }
        stage('Smoke test') {
            steps { sh 'python3 pipeline.py smoke --image "$IMAGE"' }
        }
        stage('Deliver') {
            when { branch 'main' }
            steps {
                sh 'python3 pipeline.py package --image "$IMAGE"'
                archiveArtifacts artifacts: 'out/shipping-demo.*', fingerprint: true
            }
        }
    }
    post {
        cleanup {
            sh 'if [ -n "$IMAGE" ]; then docker image rm "$IMAGE" || true; fi'
        }
    }
}
