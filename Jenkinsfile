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
        sshagent(credentials: ['app-ec2-ssh']) {

            script {
                env.OLD_IMAGE = sh(
                    script: '''
                        ssh -o StrictHostKeyChecking=accept-new \
                        ec2-user@15.206.93.83 \
                        "sudo docker inspect fastapi-app --format='{{.Config.Image}}'"
                    ''',
                    returnStdout: true
                ).trim()

                echo "Previous image: ${env.OLD_IMAGE}"
            }

            sh '''
                rollback() {
                    echo "Restoring previous image: $OLD_IMAGE"

                    ssh -o StrictHostKeyChecking=accept-new \
                    ec2-user@15.206.93.83 \
                    "sudo docker rm -f fastapi-app || true;
                     sudo docker run -d --name fastapi-app \
                     -p 8000:8000 $OLD_IMAGE"
                }

                echo "Pulling new image..."

                if ! ssh -o StrictHostKeyChecking=accept-new \
                ec2-user@15.206.93.83 \
                "sudo docker pull $IMAGE_NAME:$BUILD_NUMBER"; then
                    echo "Image pull failed."
                    exit 1
                fi

                echo "Starting new deployment..."

                if ! ssh -o StrictHostKeyChecking=accept-new \
                ec2-user@15.206.93.83 \
                "sudo docker rm -f fastapi-app || true;
                 sudo docker run -d --name fastapi-app \
                 -p 8000:8000 $IMAGE_NAME:$BUILD_NUMBER"; then
                    rollback
                    exit 1
                fi

                echo "Checking application health..."

                for i in $(seq 1 10); do
                    if ssh -o StrictHostKeyChecking=accept-new \
                    ec2-user@15.206.93.83 \
                    "curl -fsS http://127.0.0.1:8000/health"; then
                        echo "Deployment successful!"
                        exit 0
                    fi
                    sleep 5
                done

                echo "New deployment failed. Rolling back..."

                rollback

                sleep 5

                if ssh -o StrictHostKeyChecking=accept-new \
                ec2-user@15.206.93.83 \
                "curl -fsS http://127.0.0.1:8000/health"; then
                    echo "Rollback successful. Previous version restored."
                else
                    echo "Rollback failed! Manual intervention required."
                fi

                exit 1
            '''
        }
    }
}


    }
}
