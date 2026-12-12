pipeline {
    agent any
    stages {
        stage('Checkout') {
            steps {
                checkout scm
            }
        }
        stage('Test') {
            steps {
                sh 'python3 -m pytest -q || pytest -q'
            }
        }
        stage('Docker Build') {
            steps {
                sh 'docker build -t iot-dashboard:latest .'
            }
        }
    }
}
