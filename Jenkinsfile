pipeline {
    agent any

    environment {
        IMAGE_NAME = "restaurant-menu-app"
        CONTAINER_NAME = "restaurant-menu-container"
    }

    stages {
        stage('Clone Repository') {
            steps {
                git branch: 'main', url: 'https://github.com'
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
                // Maps EC2 port 8081 to container port 80 (since Jenkins uses 8080)
                sh "docker run -d --name ${CONTAINER_NAME} -p 8081:80 --restart unless-stopped ${IMAGE_NAME}:latest"
            }
        }
    }
}
