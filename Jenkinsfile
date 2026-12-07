pipeline {
    agent any

    environment {
        IMAGE_NAME = "restaurant-menu-app"
        CONTAINER_NAME = "restaurant-menu-container"
    }

    stages {
        stage('Checkout Code') {
            steps {
                checkout scm
            }
        }

        stage('Build Docker Image') {
            steps {
                sh "docker build -t ${IMAGE_NAME}:latest ."
            }
        }

        stage('Stop & Remove Old Container') {
            steps {
                sh """
                docker stop ${CONTAINER_NAME} || true
                docker rm ${CONTAINER_NAME} || true
                """
            }
        }

        stage('Deploy Container') {
            steps {
                sh "docker run -d --name ${CONTAINER_NAME} -p 8081:5000 -v restaurant-db-data:/app/data --restart unless-stopped ${IMAGE_NAME}:latest"
            }
        }
    }
}
