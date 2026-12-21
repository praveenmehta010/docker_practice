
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
