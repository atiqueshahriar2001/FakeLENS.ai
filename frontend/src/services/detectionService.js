import { api, request, requestAllPages, USE_MOCK } from './api.js'
import { mockDetection } from './mockBackend.js'

export const analyze = ({ text, model, conversation, signal }) =>
  USE_MOCK
    ? mockDetection.analyze({ text })
    : request(() =>
        api.post(
          '/detection/analyze/',
          { text, model: model || undefined, conversation: conversation || undefined },
          { signal },
        ).then((r) => r.data)
      )

export const history = ({ label, q } = {}) => {
  if (USE_MOCK) return mockDetection.history({ label, q })
  const params = new URLSearchParams()
  if (label) params.set('label', label)
  if (q) params.set('q', q)
  const query = params.toString()
  return requestAllPages(`/detection/history/${query ? `?${query}` : ''}`)
}

export const getResult = (id) =>
  USE_MOCK ? mockDetection.getResult(id) : request(() => api.get(`/detection/results/${id}/`).then((r) => r.data))

export const getExplanation = (resultId) =>
  USE_MOCK
    ? mockDetection.getResult(resultId).then((r) => r.explanation)
    : request(() => api.get(`/explainability/${resultId}/`).then((r) => r.data))

export const analytics = () =>
  USE_MOCK ? mockDetection.analytics() : request(() => api.get('/analytics/overview/').then((r) => r.data))

export const MODEL_REGISTRY = [
  { key: 'auto', label: 'Auto (language-aware)', hf: null, scope: 'All', note: 'Bangla -> BanglaBERT, English -> XLM-R base' },
  { key: 'banglabert', label: 'BanglaBERT', hf: 'csebuetnlp/banglabert', scope: 'Bangla' },
  { key: 'xlmr_base', label: 'XLM-RoBERTa base', hf: 'FacebookAI/xlm-roberta-base', scope: 'All' },
  { key: 'mbert', label: 'mBERT', hf: 'google-bert/bert-base-multilingual-cased', scope: 'All' },
  { key: 'distilbert', label: 'DistilBERT multilingual', hf: 'distilbert/distilbert-base-multilingual-cased', scope: 'All' },
]
