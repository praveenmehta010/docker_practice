
pipeline {
    agent any

    environment {
        IMAGE_NAME = 'praveenmehta010/fastapi-practice'
    }

    stages {

        stage('Build') {
            steps {
                echo 'Building Docker image...'

                sh '''
                    docker build \
                    -t $IMAGE_NAME:$BUILD_NUMBER \
                    ./backend
                '''
            }
        }

        stage('Test') {
            steps {
                echo 'Testing Docker image...'

                sh '''
                    docker run --rm \
                    $IMAGE_NAME:$BUILD_NUMBER \
                    python -c "import main; print('Application test passed')"
                '''
            }
        }

        stage('Push') {
            steps {
                echo 'Pushing image to Docker Hub...'

                withCredentials([
                    usernamePassword(
                        credentialsId: 'dockerhub-credentials',
                        usernameVariable: 'DOCKERHUB_USERNAME',
                        passwordVariable: 'DOCKERHUB_PASSWORD'
                    )
                ]) {
                    sh '''
                        echo "$DOCKERHUB_PASSWORD" | docker login \
                        -u "$DOCKERHUB_USERNAME" --password-stdin

                        docker tag $IMAGE_NAME:$BUILD_NUMBER $IMAGE_NAME:latest

                        docker push $IMAGE_NAME:$BUILD_NUMBER
                        docker push $IMAGE_NAME:latest

                        docker logout
                    '''
                }
            }
        }
	
stage('Deploy') {
    steps {
        echo 'Deploying application to EC2...'

        sh '''
            ssh -i /var/lib/jenkins/.ssh/devOps_practice-key.pem \
            -o StrictHostKeyChecking=accept-new \
            ec2-user@15.206.93.83 \
            "
                sudo docker pull $IMAGE_NAME:$BUILD_NUMBER &&
                (sudo docker rm -f fastapi-app || true) &&
                sudo docker run -d \
                    --name fastapi-app \
                    -p 8000:8000 \
                    $IMAGE_NAME:$BUILD_NUMBER
            "
        '''
    }
}

    }
}
