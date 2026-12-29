import json
from urllib.parse import urljoin

from calibre.utils.localization import _  # type: ignore

from ..lib.utils import request

from .openai import ChatgptTranslate


load_translations()  # type: ignore


class OpenRouterTranslate(ChatgptTranslate):
    """Translate with any text model available on OpenRouter.

    OpenRouter exposes an OpenAI-compatible chat completions API, so the
    request/response handling is inherited from ChatgptTranslate.
    https://openrouter.ai/docs/api-reference/overview
    """
    name = 'OpenRouter'
    alias = 'OpenRouter'
    endpoint = 'https://openrouter.ai/api/v1/chat/completions'
    api_key_hint = 'sk-or-v1-...'
    # https://openrouter.ai/docs/api-reference/errors
    api_key_errors = [
        '401', '402', 'unauthorized', 'insufficient credits', 'quota']

    concurrency_limit = 1
    request_interval = 1.0

    models: list[str] = []
    model: str | None = 'openai/gpt-4o-mini'

    def get_headers(self):
        headers = super().get_headers()
        headers.update({
            'HTTP-Referer':
                'https://github.com/bookfere/'
                'Ebook-Translator-Calibre-Plugin',
            'X-Title': 'Ebook Translator',
        })
        return headers

    def _get_models_endpoint(self):
        endpoint = (self.endpoint or self.__class__.endpoint).rstrip('/')
        suffix = '/chat/completions'
        if endpoint.endswith(suffix):
            endpoint = endpoint[:-len(suffix)]
        else:
            return urljoin(endpoint + '/', 'models')
        return endpoint + '/models'

    def get_models(self):
        response = request(
            self._get_models_endpoint(), headers=self.get_headers(),
            proxy_uri=self.proxy_uri)
        try:
            data = json.loads(response).get('data')
        except (json.JSONDecodeError, AttributeError, TypeError):
            data = None
        if not isinstance(data, list):
            raise Exception(
                _('Can not parse returned response. Raw data: {}')
                .format(response))

        models = []
        for item in data:
            if not isinstance(item, dict):
                continue
            model_id = item.get('id')
            if not model_id:
                continue
            architecture = item.get('architecture') or {}
            outputs = architecture.get('output_modalities')
            # Skip models which cannot return text (e.g. image-only models).
            if outputs and 'text' not in outputs:
                continue
            models.append(model_id)
        return sorted(models)
