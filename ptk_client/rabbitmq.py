import pika
import json
import threading
import time
from django.conf import settings


def publish_client_created(data):
    """Publie un événement de création de client"""
    try:
        connection = pika.BlockingConnection(pika.ConnectionParameters('rabbitmq'))
        channel = connection.channel()
        channel.exchange_declare(exchange='service_exchange', exchange_type='topic', durable=True)

        message = {
            'client_id': data.get('id'),
            'email': data.get('email'),
            'nom': data.get('nom'),
            'prenom': data.get('prenom'),
            'timestamp': time.time()
        }
        
        channel.basic_publish(
            exchange='service_exchange', 
            routing_key='client.created', 
            body=json.dumps(message)
        )
        print(f"📤 Published client.created: {message}")
        connection.close()
    except Exception as e:
        print(f"❌ Failed to publish client.created: {e}")


def publish_client_updated(data):
    """Publie un événement de mise à jour de client"""
    try:
        connection = pika.BlockingConnection(pika.ConnectionParameters('rabbitmq'))
        channel = connection.channel()
        channel.exchange_declare(exchange='service_exchange', exchange_type='topic', durable=True)

        message = {
            'client_id': data.get('id'),
            'email': data.get('email'),
            'nom': data.get('nom'),
            'prenom': data.get('prenom'),
            'timestamp': time.time()
        }
        
        channel.basic_publish(
            exchange='service_exchange', 
            routing_key='client.updated', 
            body=json.dumps(message)
        )
        print(f"📤 Published client.updated: {message}")
        connection.close()
    except Exception as e:
        print(f"❌ Failed to publish client.updated: {e}")


def callback_order_created(ch, method, properties, body):
    """Callback pour les événements de création de commande"""
    try:
        message = json.loads(body)
        print(f"📥 Order created event received: {message}")
        
        # Ici on pourrait ajouter de la logique métier
        # Par exemple, envoyer un email de confirmation au client
        client_id = message.get('customer_id')
        if client_id:
            print(f"📧 Envoi d'email de confirmation pour la commande {message.get('order_id')} au client {client_id}")
        
    except Exception as e:
        print(f"❌ Error processing order.created event: {e}")


def callback_product_updated(ch, method, properties, body):
    """Callback pour les événements de mise à jour de produit"""
    try:
        message = json.loads(body)
        print(f"📥 Product updated event received: {message}")
        
        # Ici on pourrait ajouter de la logique métier
        # Par exemple, notifier les clients intéressés par ce produit
        
    except Exception as e:
        print(f"❌ Error processing product.updated event: {e}")


def consume_events():
    """Consomme les événements RabbitMQ"""
    while True:
        try:
            connection = pika.BlockingConnection(pika.ConnectionParameters('rabbitmq'))
            channel = connection.channel()
            
            # Déclaration de l'exchange
            channel.exchange_declare(exchange='service_exchange', exchange_type='topic', durable=True)
            
            # Déclaration de la queue pour les événements de commande
            channel.queue_declare(queue='client_service_order_queue', durable=True)
            channel.queue_bind(
                exchange='service_exchange', 
                queue='client_service_order_queue', 
                routing_key='order.created'
            )
            
            # Déclaration de la queue pour les événements de produit
            channel.queue_declare(queue='client_service_product_queue', durable=True)
            channel.queue_bind(
                exchange='service_exchange', 
                queue='client_service_product_queue', 
                routing_key='product.updated'
            )
            
            # Configuration des callbacks
            channel.basic_consume(
                queue='client_service_order_queue', 
                on_message_callback=callback_order_created, 
                auto_ack=True
            )
            
            channel.basic_consume(
                queue='client_service_product_queue', 
                on_message_callback=callback_product_updated, 
                auto_ack=True
            )
            
            print("👂 Client service écoute les événements...")
            channel.start_consuming()
            
        except Exception as e:
            print(f"❌ Erreur RabbitMQ (consume_events) : {e}")
            time.sleep(5)


def start_consumer_thread():
    """Démarre le thread de consommation des événements"""
    thread = threading.Thread(target=consume_events, daemon=True)
    thread.start()
    print("🚀 Consumer thread démarré pour le service Client")
