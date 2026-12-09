pipeline {
    agent any
    stages {
        stage("Test") {
            steps {
                bat "pytest -v"
            }
        }
        stage("Docker Build") {
            steps {
                bat "docker build -t iot-dashboard:v1 ."
            }
        }
    }
}
