
import { useEffect, useState } from 'react'
import { Pencil, Plus, Search, Trash2, X } from 'lucide-react'
import PageHeader from '../../components/common/PageHeader'
import LoadingState from '../../components/common/LoadingState'
import ErrorState from '../../components/common/ErrorState'
import EmptyState from '../../components/common/EmptyState'
import StatusBadge from '../../components/common/StatusBadge'
import {
  getZones,
  createZone,
  updateZone,
  deleteZone,
} from '../../services/zoneService'
import type { Zone } from '../../types/business'

const initialForm = {
  name: '',
  code: '',
  city: '',
  description: '',
  is_active: true,
}

export default function ManagerZonesPage() {
  const [zones, setZones] = useState<Zone[]>([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')
  const [search, setSearch] = useState('')
  const [modalOpen, setModalOpen] = useState(false)
  const [editing, setEditing] = useState<Zone | null>(null)
  const [form, setForm] = useState(initialForm)
  const [saving, setSaving] = useState(false)

  async function loadData() {
    try {
      setLoading(true)
      setError('')
      setZones(await getZones())
    } catch {
      setError('Impossible de charger les zones.')
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    void loadData()
  }, [])

  function openCreate() {
    setEditing(null)
    setForm(initialForm)
    setModalOpen(true)
  }

  function openEdit(zone: Zone) {
    setEditing(zone)
    setForm({
      name: zone.name,
      code: zone.code,
      city: zone.city,
      description: zone.description ?? '',
      is_active: zone.is_active,
    })
    setModalOpen(true)
  }

  async function handleSubmit(event: React.FormEvent<HTMLFormElement>) {
    event.preventDefault()
    try {
      setSaving(true)
      const payload = { ...form, description: form.description || null }

      if (editing) {
        await updateZone(editing.id, payload)
      } else {
        await createZone(payload)
      }

      setModalOpen(false)
      await loadData()
    } catch {
      setError('Échec de l’enregistrement de la zone.')
    } finally {
      setSaving(false)
    }
  }

  async function handleDelete(zone: Zone) {
    if (!window.confirm(`Supprimer la zone ${zone.name} ?`)) return
    try {
      await deleteZone(zone.id)
      await loadData()
    } catch {
      setError('Impossible de supprimer cette zone. Elle est peut-être utilisée par des livreurs ou des colis.')
    }
  }

  const filtered = zones.filter((zone) =>
    `${zone.name} ${zone.code} ${zone.city}`.toLowerCase().includes(search.toLowerCase())
  )

  if (loading) return <LoadingState />

  return (
    <div>
      <PageHeader
        title="Gestion des zones"
        description="Gérez les zones géographiques de livraison."
        action={
          <button onClick={openCreate} className="flex items-center gap-2 rounded-lg bg-blue-600 px-4 py-2 text-sm text-white hover:bg-blue-700">
            <Plus size={18} /> Ajouter une zone
          </button>
        }
      />

      {error && <div className="mb-4"><ErrorState message={error} onRetry={loadData} /></div>}

      <div className="mb-5 flex items-center gap-3 rounded-xl border bg-white px-4 py-3">
        <Search size={18} className="text-slate-400" />
        <input value={search} onChange={(e) => setSearch(e.target.value)} placeholder="Rechercher par nom, code ou ville..." className="w-full border-0 bg-transparent text-sm outline-none" />
      </div>

      {filtered.length === 0 ? (
        <EmptyState title="Aucune zone trouvée" description="Ajoutez une zone pour commencer." />
      ) : (
        <div className="overflow-x-auto rounded-xl border bg-white">
          <table className="w-full text-left text-sm">
            <thead className="bg-slate-50 text-slate-600">
              <tr>
                <th className="p-4">Nom</th>
                <th className="p-4">Code</th>
                <th className="p-4">Ville</th>
                <th className="p-4">Description</th>
                <th className="p-4">Statut</th>
                <th className="p-4">Actions</th>
              </tr>
            </thead>
            <tbody className="divide-y">
              {filtered.map((zone) => (
                <tr key={zone.id}>
                  <td className="p-4 font-medium">{zone.name}</td>
                  <td className="p-4">{zone.code}</td>
                  <td className="p-4">{zone.city}</td>
                  <td className="p-4">{zone.description || '—'}</td>
                  <td className="p-4"><StatusBadge status={zone.is_active ? 'active' : 'inactive'} /></td>
                  <td className="p-4">
                    <div className="flex gap-2">
                      <button onClick={() => openEdit(zone)} className="rounded-lg p-2 text-blue-600 hover:bg-blue-50" title="Modifier"><Pencil size={17} /></button>
                      <button onClick={() => void handleDelete(zone)} className="rounded-lg p-2 text-red-600 hover:bg-red-50" title="Supprimer"><Trash2 size={17} /></button>
                    </div>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}

      {modalOpen && (
        <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/40 p-4">
          <form onSubmit={handleSubmit} className="w-full max-w-lg space-y-4 rounded-2xl bg-white p-6 shadow-xl">
            <div className="flex items-center justify-between">
              <h2 className="text-lg font-bold">{editing ? 'Modifier la zone' : 'Ajouter une zone'}</h2>
              <button type="button" onClick={() => setModalOpen(false)}><X size={20} /></button>
            </div>

            <input required minLength={2} maxLength={100} placeholder="Nom de la zone" value={form.name} onChange={(e) => setForm({ ...form, name: e.target.value })} className="w-full rounded-lg border p-3" />
            <input required minLength={2} maxLength={50} placeholder="Code de la zone" value={form.code} onChange={(e) => setForm({ ...form, code: e.target.value })} className="w-full rounded-lg border p-3" />
            <input required minLength={2} maxLength={100} placeholder="Ville" value={form.city} onChange={(e) => setForm({ ...form, city: e.target.value })} className="w-full rounded-lg border p-3" />
            <textarea placeholder="Description (facultative)" value={form.description} onChange={(e) => setForm({ ...form, description: e.target.value })} className="w-full rounded-lg border p-3" rows={3} />

            <label className="flex items-center gap-2 text-sm">
              <input type="checkbox" checked={form.is_active} onChange={(e) => setForm({ ...form, is_active: e.target.checked })} />
              Zone active
            </label>

            <div className="flex justify-end gap-3">
              <button type="button" onClick={() => setModalOpen(false)} className="rounded-lg border px-4 py-2">Annuler</button>
              <button disabled={saving} className="rounded-lg bg-blue-600 px-4 py-2 text-white disabled:opacity-50">{saving ? 'Enregistrement...' : 'Enregistrer'}</button>
            </div>
          </form>
        </div>
      )}
    </div>
  )
}
