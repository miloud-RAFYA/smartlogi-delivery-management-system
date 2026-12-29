
import { useEffect, useState } from 'react'
import { Pencil, Plus, Search, Trash2, X } from 'lucide-react'
import PageHeader from '../../components/common/PageHeader'
import LoadingState from '../../components/common/LoadingState'
import ErrorState from '../../components/common/ErrorState'
import EmptyState from '../../components/common/EmptyState'
import StatusBadge from '../../components/common/StatusBadge'
import {
  getDeliveries,
  createDelivery,
  updateDelivery,
  deleteDelivery,
} from '../../services/deliveryService'
import { getZones } from '../../services/zoneService'
import type { Delivery, Zone } from '../../types/business'

const initialForm = {
  first_name: '',
  last_name: '',
  email: '',
  vehicle: '',
  zone_id: 0,
  is_active: true,
}

export default function ManagerDeliveriesPage() {
  const [deliveries, setDeliveries] = useState<Delivery[]>([])
  const [zones, setZones] = useState<Zone[]>([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')
  const [search, setSearch] = useState('')
  const [modalOpen, setModalOpen] = useState(false)
  const [editing, setEditing] = useState<Delivery | null>(null)
  const [form, setForm] = useState(initialForm)
  const [saving, setSaving] = useState(false)

  async function loadData() {
    try {
      setLoading(true)
      setError('')
      const [deliveryData, zoneData] = await Promise.all([
        getDeliveries(),
        getZones(),
      ])
      setDeliveries(deliveryData)
      setZones(zoneData)
    } catch {
      setError('Impossible de charger les livreurs et les zones.')
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    void loadData()
  }, [])

  function openCreate() {
    setEditing(null)
    setForm({
      ...initialForm,
      zone_id: zones[0]?.id ?? 0,
    })
    setModalOpen(true)
  }

  function openEdit(delivery: Delivery) {
    setEditing(delivery)
    setForm({
      first_name: delivery.first_name,
      last_name: delivery.last_name,
      email: delivery.email,
      vehicle: delivery.vehicle,
      zone_id: delivery.zone_id,
      is_active: delivery.is_active,
    })
    setModalOpen(true)
  }

  async function handleSubmit(event: React.FormEvent<HTMLFormElement>) {
    event.preventDefault()

    try {
      setSaving(true)

      if (editing) {
        await updateDelivery(editing.id, form)
      } else {
        await createDelivery(form)
      }

      setModalOpen(false)
      await loadData()
    } catch {
      setError('Échec de l’enregistrement du livreur.')
    } finally {
      setSaving(false)
    }
  }

  async function handleDelete(delivery: Delivery) {
    if (!window.confirm(
      `Supprimer le livreur ${delivery.first_name} ${delivery.last_name} ?`
    )) return

    try {
      await deleteDelivery(delivery.id)
      await loadData()
    } catch {
      setError('Impossible de supprimer ce livreur.')
    }
  }

  const filtered = deliveries.filter((delivery) => {
    const value = `${delivery.first_name} ${delivery.last_name} ${delivery.email} ${delivery.vehicle}`
    return value.toLowerCase().includes(search.toLowerCase())
  })

  if (loading) return <LoadingState />

  return (
    <div>
      <PageHeader
        title="Gestion des livreurs"
        description="Consultez et gérez les livreurs et leurs affectations."
        action={
          <button
            onClick={openCreate}
            disabled={zones.length === 0}
            className="flex items-center gap-2 rounded-lg bg-blue-600 px-4 py-2 text-sm font-medium text-white hover:bg-blue-700 disabled:cursor-not-allowed disabled:opacity-50"
          >
            <Plus size={18} /> Ajouter un livreur
          </button>
        }
      />

      {error && <div className="mb-4"><ErrorState message={error} onRetry={loadData} /></div>}

      <div className="mb-5 flex items-center gap-3 rounded-xl border border-slate-200 bg-white px-4 py-3">
        <Search size={18} className="text-slate-400" />
        <input
          value={search}
          onChange={(e) => setSearch(e.target.value)}
          placeholder="Rechercher un livreur..."
          className="w-full border-0 bg-transparent text-sm outline-none"
        />
      </div>

      {zones.length === 0 && (
        <p className="mb-4 rounded-lg bg-amber-50 p-3 text-sm text-amber-800">
          Créez d'abord une zone avant d'ajouter un livreur.
        </p>
      )}

      {filtered.length === 0 ? (
        <EmptyState title="Aucun livreur trouvé" description="Ajoutez un livreur ou modifiez votre recherche." />
      ) : (
        <div className="overflow-x-auto rounded-xl border border-slate-200 bg-white">
          <table className="w-full text-left text-sm">
            <thead className="bg-slate-50 text-slate-600">
              <tr>
                <th className="p-4">Livreur</th>
                <th className="p-4">Email</th>
                <th className="p-4">Véhicule</th>
                <th className="p-4">Zone</th>
                <th className="p-4">Statut</th>
                <th className="p-4">Actions</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100">
              {filtered.map((delivery) => (
                <tr key={delivery.id}>
                  <td className="p-4 font-medium">
                    {delivery.first_name} {delivery.last_name}
                  </td>
                  <td className="p-4">{delivery.email}</td>
                  <td className="p-4">{delivery.vehicle}</td>
                  <td className="p-4">
                    {zones.find((zone) => zone.id === delivery.zone_id)?.name ?? `Zone #${delivery.zone_id}`}
                  </td>
                  <td className="p-4">
                    <StatusBadge status={delivery.is_active ? 'active' : 'inactive'} />
                  </td>
                  <td className="p-4">
                    <div className="flex gap-2">
                      <button onClick={() => openEdit(delivery)} className="rounded-lg p-2 text-blue-600 hover:bg-blue-50" title="Modifier">
                        <Pencil size={17} />
                      </button>
                      <button onClick={() => void handleDelete(delivery)} className="rounded-lg p-2 text-red-600 hover:bg-red-50" title="Supprimer">
                        <Trash2 size={17} />
                      </button>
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
          <form onSubmit={handleSubmit} className="max-h-[90vh] w-full max-w-lg space-y-4 overflow-y-auto rounded-2xl bg-white p-6 shadow-xl">
            <div className="flex items-center justify-between">
              <h2 className="text-lg font-bold">{editing ? 'Modifier le livreur' : 'Ajouter un livreur'}</h2>
              <button type="button" onClick={() => setModalOpen(false)}><X size={20} /></button>
            </div>

            <div className="grid grid-cols-1 gap-4 sm:grid-cols-2">
              <input required minLength={2} placeholder="Prénom" value={form.first_name} onChange={(e) => setForm({ ...form, first_name: e.target.value })} className="rounded-lg border p-3" />
              <input required minLength={2} placeholder="Nom" value={form.last_name} onChange={(e) => setForm({ ...form, last_name: e.target.value })} className="rounded-lg border p-3" />
            </div>

            <input required type="email" placeholder="Email" value={form.email} onChange={(e) => setForm({ ...form, email: e.target.value })} className="w-full rounded-lg border p-3" />
            <input required placeholder="Véhicule" value={form.vehicle} onChange={(e) => setForm({ ...form, vehicle: e.target.value })} className="w-full rounded-lg border p-3" />

            <select required value={form.zone_id} onChange={(e) => setForm({ ...form, zone_id: Number(e.target.value) })} className="w-full rounded-lg border p-3">
              <option value={0}>Choisir une zone</option>
              {zones.map((zone) => <option key={zone.id} value={zone.id}>{zone.name} — {zone.city}</option>)}
            </select>

            <label className="flex items-center gap-2 text-sm">
              <input type="checkbox" checked={form.is_active} onChange={(e) => setForm({ ...form, is_active: e.target.checked })} />
              Livreur actif
            </label>

            <div className="flex justify-end gap-3">
              <button type="button" onClick={() => setModalOpen(false)} className="rounded-lg border px-4 py-2">Annuler</button>
              <button disabled={saving || form.zone_id <= 0} className="rounded-lg bg-blue-600 px-4 py-2 text-white disabled:opacity-50">
                {saving ? 'Enregistrement...' : 'Enregistrer'}
              </button>
            </div>
          </form>
        </div>
      )}
    </div>
  )
}
