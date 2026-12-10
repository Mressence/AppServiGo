from django.core.management.base import BaseCommand
from django.utils import timezone
from accounts.models import User
from catalog.models import Category, ServiceType
from technicians.models import TechnicianProfile, TechnicianAvailability
from service_requests.models import ServiceRequest, TechnicianReview
from stage4.models import FAQ

class Command(BaseCommand):
    help="Crea técnicos ficticios, perfiles con coordenadas y FAQ para demostración."
    def handle(self,*args,**kwargs):
        specialties=[
          ("Plomería","Plomero residencial",5,8.4270,-82.4300,"David, Chiriquí"),
          ("Electricidad","Electricista certificado",7,8.9830,-79.5200,"Ciudad de Panamá"),
          ("Aire acondicionado","Técnico HVAC",6,7.9700,-80.4300,"Chitré, Herrera"),
          ("Pintura","Pintor de interiores",4,8.1000,-80.9700,"Santiago, Veraguas"),
          ("Carpintería","Carpintero y muebles",9,9.3600,-79.9000,"Colón"),
          ("Jardinería","Paisajismo y mantenimiento",3,8.8800,-79.7800,"La Chorrera, Panamá Oeste"),
        ]
        customers=[]
        for n in range(1,4):
            u,_=User.objects.get_or_create(username=f"cliente_demo{n}",defaults={"email":f"cliente{n}@demo.servigo.test","first_name":f"Cliente Demo {n}","role":User.Role.USUARIO})
            u.set_password("DemoServiGo!2026");u.save()
            customers.append(u)
        created=0
        for idx,(category,title,exp,lat,lon,location_name) in enumerate(specialties,1):
            cat,_=Category.objects.get_or_create(name=category,defaults={"active":True});cat.active=True;cat.save(update_fields=["active"])
            st,_=ServiceType.objects.get_or_create(category=cat,name=f"Servicio de {category.lower()}",defaults={"active":True,"description":"Servicio de demostración."});st.active=True;st.save(update_fields=["active"])
            username=f"tecnico_demo{idx}"
            user,_=User.objects.get_or_create(username=username,defaults={"email":f"{username}@demo.servigo.test","first_name":("Alex","María","José","Carlos","Daniel","Sofía")[idx-1],"last_name":"Profesional","role":User.Role.TECNICO})
            user.set_password("DemoServiGo!2026");user.role=User.Role.TECNICO;user.save()
            profile,_=TechnicianProfile.objects.get_or_create(user=user,defaults={"professional_title":title,"category":cat,"description":f"Profesional ficticio de {category} ubicado en {location_name} para probar perfiles, agenda y mapa.","experience":exp,"status":TechnicianProfile.Status.APROBADO,"latitude":lat,"longitude":lon})
            profile.professional_title=title;profile.category=cat;profile.status=TechnicianProfile.Status.APROBADO;profile.latitude=lat;profile.longitude=lon;profile.description=f"Profesional ficticio de {category} ubicado en {location_name} para probar perfiles, agenda y mapa.";profile.save()
            # Elimina el horario antiguo de prueba y carga una agenda semanal consistente.
            TechnicianAvailability.objects.filter(technician=user,weekday=1,start_time="09:00",end_time="17:00").delete()
            # Horarios de prueba completos: lunes a viernes 8:00-17:00 y sábado 9:00-13:00.
            for weekday in range(5):
                TechnicianAvailability.objects.get_or_create(technician=user,weekday=weekday,start_time="08:00",end_time="17:00")
            TechnicianAvailability.objects.get_or_create(technician=user,weekday=5,start_time="09:00",end_time="13:00")
            # Create a synthetic completed service and 1-5 star sample rating once.
            sr,created_sr=ServiceRequest.objects.get_or_create(requester=customers[(idx-1)%3],service_type=st,description=f"Reseña ficticia de demostración para {title}.",address="Ubicación de prueba",assigned_technician=user,defaults={"status":ServiceRequest.Status.COMPLETADA})
            TechnicianReview.objects.get_or_create(service_request=sr,defaults={"technician":user,"reviewer":sr.requester,"rating":5 if idx%2 else 4,"comment":"Perfil y reseña ficticios para probar la interfaz."})
            created+=1
        faq_rows=[
          ("¿Cómo solicito un servicio?","Explora el catálogo, selecciona un técnico y envía tu solicitud con descripción, ubicación y fecha.","Solicitudes"),
          ("¿Cómo acepto una cotización?","Abre el detalle de tu solicitud, revisa el precio y condiciones y usa la acción de aceptar si estás de acuerdo.","Cotizaciones"),
          ("¿Los pagos son reales?","No. Los pagos de esta versión son demostraciones; no se debita dinero. PayPal está etiquetado como Sandbox simulado.","Pagos"),
          ("¿Cuándo puedo usar el chat?","El chat privado se habilita entre el cliente y técnico asignado tras aceptar la cotización y se cierra al completar o cancelar el servicio.","Chat"),
          ("¿Cómo califico al técnico?","Cuando la solicitud está completada, el cliente puede dejar una calificación de 1 a 5 y un comentario.","Reseñas"),
        ]
        for question,answer,category in faq_rows: FAQ.objects.get_or_create(question=question,defaults={"answer":answer,"category":category,"active":True})
        self.stdout.write(self.style.SUCCESS(f"Demo cargada. Técnicos: {created}. Contraseña de cuentas demo: DemoServiGo!2026 (cámbiala en un entorno compartido)."))
