from django.core.management.base import BaseCommand
from accounts.models import User
from catalog.models import Category, ServiceType
from technicians.models import TechnicianProfile, TechnicianAvailability
from service_requests.models import ServiceRequest, TechnicianReview
from stage4.models import FAQ


class Command(BaseCommand):
    help = "Completa datos ficticios de ServiGo sin duplicar ni reemplazar cuentas existentes."

    TECHNICIANS = [
        ("Plomería", "Plomero residencial", "Alex", 5, 8.4270, -82.4300),
        ("Electricidad", "Electricista certificado", "María", 7, 8.4380, -82.4240),
        ("Aire acondicionado", "Técnico HVAC", "José", 6, 8.4160, -82.4380),
        ("Pintura", "Pintor de interiores", "Carlos", 4, 8.4480, -82.4450),
        ("Carpintería", "Carpintero y muebles", "Daniel", 9, 8.4050, -82.4100),
        ("Jardinería", "Paisajismo y mantenimiento", "Sofía", 3, 8.4620, -82.4200),
        ("Refrigeración", "Técnico en refrigeración", "Luis", 8, 8.3900, -82.4550),
        ("Limpieza", "Especialista en limpieza", "Ana", 4, 8.4750, -82.4380),
        ("Cerrajería", "Cerrajero residencial", "Miguel", 10, 8.4300, -82.4700),
        ("Albañilería", "Maestro de obra", "Valeria", 6, 8.4000, -82.3900),
        ("Tecnología", "Soporte técnico e informática", "Andrés", 5, 8.4550, -82.4000),
        ("Instalaciones", "Instalador de equipos", "Camila", 7, 8.4120, -82.4650),
    ]

    FAQS = [
        ("¿Cómo solicito un servicio?", "Explora el catálogo, selecciona el servicio y envía tu solicitud con una descripción clara, dirección y fecha preferida.", "Solicitudes"),
        ("¿Cómo elijo un técnico?", "Compara perfiles, especialidades, experiencia y reseñas. Abre el perfil para revisar sus datos antes de enviar una solicitud.", "Técnicos"),
        ("¿Cómo acepto una cotización?", "Abre el detalle de tu solicitud, revisa el precio y las condiciones y utiliza la opción de aceptar si estás de acuerdo.", "Cotizaciones"),
        ("¿Puedo cancelar una solicitud?", "Las opciones de cancelación dependen del estado de la solicitud. Entra al detalle para consultar las acciones disponibles.", "Solicitudes"),
        ("¿Los pagos son reales?", "Los pagos con tarjeta y Yappy de esta versión son simulaciones. PayPal se encuentra en Sandbox y no debe usarse como cobro de producción.", "Pagos"),
        ("¿Cómo funciona el chat?", "El chat privado se habilita entre el cliente y el técnico asignado cuando la solicitud alcanza un estado compatible.", "Chat"),
        ("¿Cómo califico al técnico?", "Cuando el servicio esté completado, el cliente podrá publicar una reseña y una calificación de 1 a 5 estrellas.", "Reseñas"),
        ("¿Las ubicaciones del mapa son en tiempo real?", "No necesariamente. Los pines sin coordenadas GPS registradas usan una ubicación aproximada de demostración y se identifican como tal.", "Mapa"),
        ("¿Qué hago si tengo un problema?", "Abre el Centro de ayuda, crea un ticket y describe el inconveniente. Puedes adjuntar imágenes JPG, PNG o WEBP.", "Soporte"),
        ("¿Cuándo se cierra un ticket?", "Los tickets se cierran automáticamente después de 72 horas sin actividad. El contador muestra el tiempo estimado restante.", "Soporte"),
        ("¿Puedo cambiar mi contraseña?", "Utiliza la opción de cambio de contraseña de tu cuenta y evita compartir tus credenciales.", "Cuenta"),
        ("¿Cómo actualizo mis datos?", "Entra a tu perfil para revisar y actualizar los datos personales que la plataforma permita modificar.", "Cuenta"),
        ("¿Qué significa técnico aprobado?", "Significa que el perfil pasó la revisión administrativa y puede aparecer en el catálogo y en el mapa.", "Técnicos"),
        ("¿Puedo pedir varios servicios?", "Sí. Puedes crear solicitudes independientes para cada trabajo y consultar su avance desde tu cuenta.", "Solicitudes"),
        ("¿Cómo protejo mi cuenta?", "Usa una contraseña única, cierra sesión en equipos compartidos y no envíes datos de tarjeta o contraseñas por el chat.", "Seguridad"),
    ]

    def handle(self, *args, **options):
        customers = []
        for number in range(1, 4):
            username = f"cliente_demo{number}"
            user, created = User.objects.get_or_create(
                username=username,
                defaults={"email": f"cliente{number}@demo.servigo.test", "first_name": f"Cliente Demo {number}", "role": User.Role.USUARIO},
            )
            if created:
                user.set_password("DemoServiGo!2026")
                user.save(update_fields=["password"])
            customers.append(user)

        created_profiles = 0
        created_requests = 0
        created_reviews = 0
        for index, (category_name, title, first_name, experience, lat, lng) in enumerate(self.TECHNICIANS, 1):
            category = Category.objects.filter(name__iexact=category_name).first()
            if category is None and category_name == "Electricidad":
                category = Category.objects.filter(name__iexact="Electricista").first()
            if category is None:
                category = Category.objects.create(name=category_name, active=True)
            if not category.active:
                category.active = True
                category.save(update_fields=["active"])
            service_type, _ = ServiceType.objects.get_or_create(
                category=category,
                name=f"Servicio de {category_name.lower()}",
                defaults={"active": True, "description": f"Servicio de demostración de {category_name.lower()}."},
            )
            if not service_type.active:
                service_type.active = True
                service_type.save(update_fields=["active"])

            username = f"tecnico_demo{index}"
            user, created_user = User.objects.get_or_create(
                username=username,
                defaults={"email": f"{username}@demo.servigo.test", "first_name": first_name, "last_name": "Profesional", "role": User.Role.TECNICO},
            )
            if created_user:
                user.set_password("DemoServiGo!2026")
            # Estas cuentas tienen un prefijo reservado para la demo; asegurar el rol correcto
            # no modifica usuarios reales ni sus contraseñas.
            if user.role != User.Role.TECNICO:
                user.role = User.Role.TECNICO
            user.save(update_fields=["password", "role"] if created_user else ["role"])
            profile, created_profile = TechnicianProfile.objects.get_or_create(
                user=user,
                defaults={"professional_title": title, "category": category, "description": f"Perfil ficticio de demostración para {category_name} en David y alrededores, Chiriquí.", "experience": experience, "status": TechnicianProfile.Status.APROBADO, "latitude": lat, "longitude": lng},
            )
            # Actualiza solo cuentas demo identificadas por este comando; no modifica técnicos reales.
            profile.professional_title = title
            profile.category = category
            profile.status = TechnicianProfile.Status.APROBADO
            profile.experience = experience
            profile.latitude = lat
            profile.longitude = lng
            profile.description = f"Profesional ficticio de {category_name} para pruebas de catálogo, agenda y mapa. Ubicación aproximada de demostración en David, Chiriquí."
            profile.save()
            created_profiles += int(created_profile)

            for weekday in range(5):
                TechnicianAvailability.objects.get_or_create(technician=user, weekday=weekday, start_time="08:00", end_time="17:00")
            TechnicianAvailability.objects.get_or_create(technician=user, weekday=5, start_time="09:00", end_time="13:00")

            customer = customers[(index - 1) % len(customers)]
            description = f"Servicio completado de demostración #{index}: {title}."
            service_request = ServiceRequest.objects.filter(requester=customer, service_type=service_type, description=description).first()
            if service_request is None:
                service_request = ServiceRequest.objects.create(
                    requester=customer, service_type=service_type, description=description,
                    address="Ubicación ficticia de demostración, David, Chiriquí",
                    assigned_technician=user, status=ServiceRequest.Status.COMPLETADA,
                )
                created_requests += 1
            review, created_review = TechnicianReview.objects.get_or_create(
                service_request=service_request,
                defaults={"technician": user, "reviewer": customer, "rating": 5 if index % 2 else 4, "comment": "Reseña ficticia de demostración para mostrar la experiencia del perfil."},
            )
            created_reviews += int(created_review)

        created_faqs = 0
        for order, (question, answer, category) in enumerate(self.FAQS, 1):
            _, created = FAQ.objects.get_or_create(
                question=question,
                defaults={"answer": answer, "category": category, "active": True, "order": order},
            )
            created_faqs += int(created)

        self.stdout.write(self.style.SUCCESS(
            "Datos de demostración listos. "
            f"Perfiles nuevos: {created_profiles}; servicios completados nuevos: {created_requests}; "
            f"reseñas nuevas: {created_reviews}; preguntas frecuentes nuevas: {created_faqs}."
        ))
        self.stdout.write("Las cuentas existentes y sus contraseñas no se reemplazan. Solo las cuentas demo recién creadas usan DemoServiGo!2026.")
