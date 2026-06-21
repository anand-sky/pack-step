import type { PackagingOption } from '../types/api'

interface OptionCardProps {
  option: PackagingOption
  selected: boolean
  onSelect: (id: string) => void
}

const mediumLabels: Record<string, string> = {
  paper: 'Paper wrap',
  plastic_film: 'Plastic film',
  flute_medium: 'Corrugated flute',
}

function formatMedium(medium: string): string {
  return mediumLabels[medium] ?? medium
}

function formatWrappingDetail(wrapping: PackagingOption['recommendation']['wrapping']): string {
  const parts = [
    formatMedium(wrapping.medium),
    `${wrapping.rounds} layer${wrapping.rounds === 1 ? '' : 's'}`,
  ]
  if (wrapping.paper_gsm != null) {
    parts.push(`${wrapping.paper_gsm} gsm`)
  }
  if (wrapping.film_thickness_microns != null) {
    parts.push(`${wrapping.film_thickness_microns} µm`)
  }
  if (wrapping.flute) {
    parts.push(`Flute ${wrapping.flute.flute_type}`)
  }
  return parts.join(' · ')
}

export function OptionCard({ option, selected, onSelect }: OptionCardProps) {
  const { recommendation } = option
  const { wrapping, inner_dimensions, fefco, calculations } = recommendation
  const weight = calculations.weight_summary

  return (
    <article className={`option-card${selected ? ' selected' : ''}`}>
      <div className="option-card-header">
        <div className="option-card-title-row">
          <p className="option-id">{option.id === 'recommended' ? 'Top pick' : option.label}</p>
          <div className="efficiency-badge" aria-label={`${(fefco.efficiency_score * 100).toFixed(0)} percent efficiency`}>
            <span className="efficiency-value">{(fefco.efficiency_score * 100).toFixed(0)}%</span>
            <span className="efficiency-label">efficiency</span>
          </div>
        </div>
        <h3>{option.label}</h3>
        <p className="option-tagline">{option.tagline}</p>
      </div>

      <dl className="option-details">
        <div>
          <dt>Box style</dt>
          <dd>
            <strong>{fefco.code}</strong> · {fefco.name}
          </dd>
        </div>
        <div>
          <dt>Inner size</dt>
          <dd>
            {inner_dimensions.length_mm.toFixed(0)} × {inner_dimensions.width_mm.toFixed(0)} ×{' '}
            {inner_dimensions.height_mm.toFixed(0)} mm
          </dd>
        </div>
        <div>
          <dt>Wrapping</dt>
          <dd>{formatWrappingDetail(wrapping)}</dd>
        </div>
        <div>
          <dt>Total weight</dt>
          <dd>
            {weight.total_packed_weight_kg.toFixed(2)} kg
            <span className="muted"> (+{weight.weight_increase_percent.toFixed(1)}%)</span>
          </dd>
        </div>
      </dl>

      <button
        type="button"
        className={`option-card-button${selected ? ' selected' : ''}`}
        onClick={() => onSelect(option.id)}
      >
        {selected ? 'Selected' : 'Choose this option'}
      </button>
    </article>
  )
}
