import requests
from django.conf import settings

class GoogleFitIntegration:
    def __init__(self, access_token):
        self.access_token = access_token
        self.base_url = "https://www.googleapis.com/fitness/v1"
    
    def get_dataset(self, data_source_id, dataset_id):
        headers = {'Authorization': f'Bearer {self.access_token}'}
        response = requests.get(f'{self.base_url}/users/me/dataSources/{data_source_id}/datasets/{dataset_id}', headers=headers)
        return response.json()