export type ProductMaterial =
  | 'metal'
  | 'wood'
  | 'ceramic'
  | 'glass'
  | 'plastic'
  | 'rubber'
  | 'textile'
  | 'composite'
  | 'other'

export type ProductShape = 'rectangular' | 'cylindrical' | 'irregular'

export type WrappingMedium = 'paper' | 'plastic_film' | 'flute_medium'

export interface ProductInput {
  length_m: number
  width_m: number
  height_m: number
  weight_kg: number
  product_material: ProductMaterial
  product_shape: ProductShape
  wrapping_material: WrappingMedium
}

export interface FluteSpec {
  flute_type: 'E' | 'B' | 'C' | 'A'
  outer_liner_gsm: number
  medium_gsm: number
  inner_liner_gsm: number
}

export interface WrappingChoice {
  medium: WrappingMedium
  rounds: number
  flute: FluteSpec | null
  paper_gsm: number | null
  film_thickness_microns: number | null
  confidence: number
}

export interface InnerDimensions {
  length_mm: number
  width_mm: number
  height_mm: number
}

export interface FefcoStyle {
  code: string
  name: string
  efficiency_score: number
  confidence: number
}

export interface WeightSummary {
  product_weight_kg: number
  wrapping_weight_kg: number
  total_packed_weight_kg: number
  weight_increase_percent: number
}

export interface PackagingRecommendation {
  inputs: ProductInput
  wrapping: WrappingChoice
  inner_dimensions: InnerDimensions
  fefco: FefcoStyle
  calculations: {
    weight_summary: WeightSummary
    fefco: {
      volume_waste_ratio: number
    }
  }
}

export interface PackagingOption {
  id: string
  label: string
  tagline: string
  recommendation: PackagingRecommendation
}

export interface PackagingOptionsResponse {
  inputs: ProductInput
  options: PackagingOption[]
}

export interface HealthResponse {
  status: string
  models_ready: boolean
}

export interface ApiErrorDetail {
  loc: (string | number)[]
  msg: string
  type: string
}
