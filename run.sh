while true; do
    hypercorn -b 0.0.0.0:443 --certfile /etc/letsencrypt/live/randomcoin.ru/fullchain.pem --keyfile /etc/letsencrypt/live/randomcoin.ru/privkey.pem main:app
done