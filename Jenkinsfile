pipeline {
    agent any

    environment {
        IMAGE_NAME = "restaurant-menu-app"
        CONTAINER_NAME = "restaurant-menu-container"
        DB_HOST = "restaurant-db.c3eemm64gh87.ap-south-1.rds.amazonaws.com"
        DB_NAME = "RestaurantDB"
        DB_USER = "admin"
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

        stage('Deploy Container with RDS Connection') {
            steps {
                withCredentials([string(credentialsId: 'rds-db-password', variable: 'DB_PASS')]) {
                    sh """
                    docker run -d --name ${CONTAINER_NAME} \
                      -p 8081:5000 \
                      -e DB_HOST="${DB_HOST}" \
                      -e DB_NAME="${DB_NAME}" \
                      -e DB_USER="${DB_USER}" \
                      -e DB_PASS="\${DB_PASS}" \
                      --restart unless-stopped \
                      ${IMAGE_NAME}:latest
                    """
                }
            }
        }
    }
}
