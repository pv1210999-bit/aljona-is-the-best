from django.core.exceptions import ValidationError
from django.test import TestCase
from rest_framework.test import APITestCase

from .models import Article


class ArticleModelTests(TestCase):
    def test_id_and_timestamps_are_set_on_create(self):
        article = Article.objects.create(title='Title', content='Content')

        self.assertIsInstance(article.pk, int)
        self.assertIsNotNone(article.created_at)
        self.assertIsNotNone(article.updated_at)

    def test_only_updated_at_changes_on_save(self):
        article = Article.objects.create(title='Title', content='Content')
        created_at, updated_at = article.created_at, article.updated_at

        article.title = 'New title'
        article.save()
        article.refresh_from_db()

        self.assertEqual(article.created_at, created_at)
        self.assertGreater(article.updated_at, updated_at)

    def test_title_and_content_are_required(self):
        with self.assertRaises(ValidationError) as cm:
            Article().full_clean()

        self.assertEqual(set(cm.exception.message_dict), {'title', 'content'})

    def test_title_is_limited_to_255_characters(self):
        Article(title='a' * 255, content='Content').full_clean()
        with self.assertRaises(ValidationError):
            Article(title='a' * 256, content='Content').full_clean()


class ArticleApiTests(APITestCase):
    list_url = '/api/articles/'
    missing_url = '/api/articles/999999/'

    def setUp(self):
        self.article = Article.objects.create(title='Title', content='Content')
        self.detail_url = f'/api/articles/{self.article.pk}/'

    def test_list_returns_array_of_articles(self):
        response = self.client.get(self.list_url)

        self.assertEqual(response.status_code, 200)
        self.assertIsInstance(response.json(), list)
        self.assertEqual([a['id'] for a in response.json()], [self.article.pk])

    def test_list_is_empty_array_without_articles(self):
        Article.objects.all().delete()
        response = self.client.get(self.list_url)

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), [])

    def test_retrieve(self):
        response = self.client.get(self.detail_url)

        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            set(response.json()),
            {'id', 'title', 'content', 'created_at', 'updated_at'},
        )
        self.assertEqual(response.json()['title'], 'Title')

    def test_create(self):
        data = {'title': 'New', 'content': 'Text'}
        response = self.client.post(self.list_url, data, format='json')

        self.assertEqual(response.status_code, 201)
        article = Article.objects.get(pk=response.json()['id'])
        self.assertEqual((article.title, article.content), ('New', 'Text'))

    def test_create_with_invalid_data_returns_400(self):
        for data in (
            {},
            {'title': 'No content'},
            {'title': '', 'content': 'Text'},
            {'title': 'a' * 256, 'content': 'Text'},
        ):
            with self.subTest(data=data):
                response = self.client.post(self.list_url, data, format='json')
                self.assertEqual(response.status_code, 400)
        self.assertEqual(Article.objects.count(), 1)

    def test_patch_changes_only_given_fields(self):
        response = self.client.patch(
            self.detail_url, {'title': 'Changed'}, format='json'
        )

        self.assertEqual(response.status_code, 200)
        self.article.refresh_from_db()
        self.assertEqual(self.article.title, 'Changed')
        self.assertEqual(self.article.content, 'Content')

    def test_patch_ignores_read_only_fields(self):
        response = self.client.patch(
            self.detail_url,
            {'id': 5000, 'created_at': '2000-01-01T00:00:00Z'},
            format='json',
        )

        self.assertEqual(response.status_code, 200)
        created_at = self.article.created_at
        self.article.refresh_from_db()
        self.assertEqual(self.article.created_at, created_at)
        self.assertFalse(Article.objects.filter(pk=5000).exists())

    def test_delete(self):
        response = self.client.delete(self.detail_url)

        self.assertEqual(response.status_code, 204)
        self.assertFalse(Article.objects.exists())

    def test_missing_article_returns_404(self):
        for method in ('get', 'patch', 'delete'):
            with self.subTest(method=method):
                response = getattr(self.client, method)(self.missing_url)
                self.assertEqual(response.status_code, 404)

    def test_put_is_not_allowed(self):
        data = {'title': 'New', 'content': 'Text'}
        response = self.client.put(self.detail_url, data, format='json')

        self.assertEqual(response.status_code, 405)
