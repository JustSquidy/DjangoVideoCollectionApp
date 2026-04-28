from django.test import TestCase
from django.urls import reverse
from .models import Video
from django.db import IntegrityError
from django.core.exceptions import ValidationError


# Create your tests here.
class TestHomePageMessgaege(TestCase):
    def test_home_page_message(self):
        url = reverse('home')
        response = self.client.get(url)
        self.assertContains(response, 'Random Video Collection')

class TestAddVideo(TestCase):
    def test_add_video(self):
        valid_video = {
            'name': 'How to Fish with ZERO Experience',
            'url': 'https://www.youtube.com/watch?v=asJ_Y6ZUiGQ',
            'notes': 'This is a test video.'
        }

        url = reverse('add_video')
        response = self.client.post(url, data=valid_video, follow=True)

        self.assertTemplateUsed('video_collection/video_list.html')

        self.assertContains(response, 'How to Fish with ZERO Experience')
        self.assertContains(response, 'https://www.youtube.com/watch?v=asJ_Y6ZUiGQ')
        self.assertContains(response, 'This is a test video.')

        video_count = Video.objects.count()
        self.assertEqual(video_count, 1)

        video = Video.objects.first()

        self.assertEqual('How to Fish with ZERO Experience', video.name)
        self.assertEqual('https://www.youtube.com/watch?v=asJ_Y6ZUiGQ', video.url)
        self.assertEqual('This is a test video.', video.notes)

    def test_add_video_with_invalid_url(self):
        invalid_video_urls = [
            'https://www.youtube.com/watch@#@',
            'https://www.youtube.com/watch!@#',
            'https://www.youtube.com/watch>?',
            'https://www.github.com'
        ]
        
        for invalid_video_url in invalid_video_urls:

            new_video = {
                'name': 'example',
                'url': invalid_video_url,
                'notes': 'Example Notes.'
            }

            url = reverse('add_video')
            response = self.client.post(url, new_video)

            self.assertTemplateUsed('video_collection/add.html')

            messages = response.context['messages']
            message_texts = [message.message for message in messages]

            self.assertIn('Invalid YouTube URL.', message_texts)


class TestVideoList(TestCase):
    def test_all_videos_displayed_in_correct_order(self):
        v1 = Video.objects.create(name='ZXY', url='https://www.youtube.com/watch?v=videoA', notes='example notes')
        v2 = Video.objects.create(name='abc', url='https://www.youtube.com/watch?v=videoB', notes='example notes')
        v3 = Video.objects.create(name='AAA', url='https://www.youtube.com/watch?v=videoC', notes='example notes')

        expected_order = [v3, v2, v1]
        url = reverse('video_list')
        response = self.client.get(url)

        videos_in_response = list(response.context['videos'])
        self.assertEqual(videos_in_response, expected_order)

    def test_no_videos_message(self):
        url = reverse('video_list')
        response = self.client.get(url)
        self.assertContains(response, 'No videos found.')
        self.assertEqual(0, len(response.context['videos']))

    def test_video_number_message_one_video(self):
        v1 = Video.objects.create(name='ZXY', url='https://www.youtube.com/watch?v=videoA', notes='example notes')
        url = reverse('video_list')
        response = self.client.get(url)

        self.assertContains(response, '1 Video')
        self.assertNotContains(response, '1 Videos')

    def test_video_number_message_two_video(self):
        v1 = Video.objects.create(name='ZXY', url='https://www.youtube.com/watch?v=videoA', notes='example notes')
        v2 = Video.objects.create(name='abc', url='https://www.youtube.com/watch?v=videoB', notes='example notes')
        
        url = reverse('video_list')
        response = self.client.get(url)

        self.assertContains(response, '2 Videos')

class TestVideoDetail(TestCase):
    # This test verifies that the video detail page shows all the correct information for the video given
    def test_video_detail_page_shows_all_video_information(self):
        v1 = Video.objects.create(name='Test Video', url='https://www.youtube.com/watch?v=videoA', notes='Test Notes')
        
        url = reverse('video_detail', args=[v1.id])
        response = self.client.get(url)
        
        self.assertContains(response, 'Test Video')
        self.assertContains(response, 'Test Notes')
        self.assertContains(response, 'https://www.youtube.com/watch?v=videoA')
        self.assertContains(response, 'videoA')
    # This tests to see if the video returns a 404 page if the video is not found
    def test_video_detail_page_404_for_nonexistent_video(self):
        url = reverse('video_detail', args=[999])
        response = self.client.get(url)
        
        self.assertEqual(response.status_code, 404)

class TestVideoModel(TestCase):

    def test_invalid_url_raises_validation_error(self):
        invalid_video_urls = [
            'https://www.youtube.com/watch@#@',
            'https://www.youtube.com/watch!@#',
            'https://www.youtube.com/watch>?',
            'https://www.github.com'
        ]
    
        for invalid_video_url in invalid_video_urls:

            with self.assertRaises(ValidationError):
                
                Video.objects.create(name='example', url=invalid_video_url, notes='Example Notes.')
    
    def test_duplicate_video_raises_integrity_error(self):
        v1 = Video.objects.create(name='ZXY', url='https://www.youtube.com/watch?v=videoA', notes='example notes')
        with self.assertRaises(IntegrityError):
            Video.objects.create(name='ZXY', url='https://www.youtube.com/watch?v=videoA', notes='example notes')