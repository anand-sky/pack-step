import type {
  ApiErrorDetail,
  HealthResponse,
  PackagingOptionsResponse,
  ProductInput,
} from '../types/api'

const API_BASE = import.meta.env.VITE_API_BASE ?? '/api'

async function parseError(response: Response): Promise<string> {
  try {
    const body = (await response.json()) as { detail?: string | ApiErrorDetail[] }
    if (Array.isArray(body.detail)) {
      return body.detail.map((item) => item.msg).join(' ')
    }
    if (typeof body.detail === 'string') {
      return body.detail
    }
  } catch {
    // fall through
  }
  return `Request failed (${response.status})`
}

export async function fetchHealth(): Promise<HealthResponse> {
  const response = await fetch(`${API_BASE}/health`)
  if (!response.ok) {
    throw new Error(await parseError(response))
  }
  return response.json() as Promise<HealthResponse>
}

export async function fetchRecommendations(
  product: ProductInput,
): Promise<PackagingOptionsResponse> {
  const response = await fetch(`${API_BASE}/v1/recommend/options`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(product),
  })
  if (!response.ok) {
    throw new Error(await parseError(response))
  }
  return response.json() as Promise<PackagingOptionsResponse>
}
