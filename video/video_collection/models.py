from django.db import models
from urllib import parse
from django.core.exceptions import ValidationError

# This class represents a video in the collection. That video contains a name, a URL, and optional notes.
class Video(models.Model):
    name = models.CharField(max_length=255)
    url = models.CharField(max_length=400)
    notes = models.TextField(blank=True, null=True)
    video_id = models.CharField(max_length=40, unique=True)

    def save(self, *args, **kwargs):
        # Validates YouTube URL format and extracts the video ID.
        url_component = parse.urlparse(self.url)
        
        if url_component.scheme != 'https':
            raise ValidationError(f'Invalid Youtube URL {self.url}')
        
        if url_component.netloc != 'www.youtube.com':
            raise ValidationError(f'Invalid Youtube URL {self.url}')
        
        if url_component.path != '/watch':
            raise ValidationError(f'Invalid Youtube URL {self.url}')
        query_string = url_component.query
        # If the query string is empty, raise a ValidationError
        if not query_string:
            raise ValidationError(f'Invalid Youtube URL {self.url}')
        parameters = parse.parse_qs(query_string, strict_parsing=True)
        v_parameters_list = parameters.get('v')
        # If the 'v' parameter is not found in the URL, raise a ValidationError
        if not v_parameters_list:
            raise ValidationError(f'Invalid Youtube URL, missing parameters {self.url}')
        self.video_id = v_parameters_list[0]

        super().save(*args, **kwargs)
 
    def __str__(self): # 
        return f'ID: {self.pk}, Name: {self.name}, URL: {self.url}, Video ID: {self.video_id}, Notes: {self.notes[:200]}'