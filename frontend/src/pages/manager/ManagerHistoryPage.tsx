
import { useEffect, useState } from 'react'
import { Pencil, Plus, Search, Trash2, X } from 'lucide-react'
import PageHeader from '../../components/common/PageHeader'
import LoadingState from '../../components/common/LoadingState'
import ErrorState from '../../components/common/ErrorState'
import EmptyState from '../../components/common/EmptyState'
import StatusBadge from '../../components/common/StatusBadge'
import {
  getDeliveryHistory,
  createHistoryRecord,
  updateHistoryRecord,
  deleteHistoryRecord,
} from '../../services/historyService'
import { getPackages } from '../../services/packageService'
import type { DeliveryHistory, Package } from '../../types/business'

const initialForm = {
  package_id: 0,
  status: '',
  comment: '',
}

export default function ManagerHistoryPage() {
  const [history, setHistory] = useState<DeliveryHistory[]>([])
  const [packages, setPackages] = useState<Package[]>([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')
  const [search, setSearch] = useState('')
  const [modalOpen, setModalOpen] = useState(false)
  const [editing, setEditing] = useState<DeliveryHistory | null>(null)
  const [form, setForm] = useState(initialForm)
  const [saving, setSaving] = useState(false)

  async function loadData() {
    try {
      setLoading(true)
      setError('')
      const [historyData, packageData] = await Promise.all([
        getDeliveryHistory(),
        getPackages(),
      ])
      setHistory(historyData)
      setPackages(packageData)
    } catch {
      setError('Impossible de charger l’historique.')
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
      package_id: packages[0]?.id ?? 0,
    })
    setModalOpen(true)
  }

  function openEdit(record: DeliveryHistory) {
    setEditing(record)
    setForm({
      package_id: record.package_id,
      status: record.status,
      comment: record.comment ?? '',
    })
    setModalOpen(true)
  }

  async function handleSubmit(event: React.FormEvent<HTMLFormElement>) {
    event.preventDefault()
    try {
      setSaving(true)
      const payload = {
        ...form,
        comment: form.comment || null,
      }

      if (editing) {
        await updateHistoryRecord(editing.id, payload)
      } else {
        await createHistoryRecord(payload)
      }

      setModalOpen(false)
      await loadData()
    } catch {
      setError('Échec de l’enregistrement de l’historique.')
    } finally {
      setSaving(false)
    }
  }

  async function handleDelete(record: DeliveryHistory) {
    if (!window.confirm(`Supprimer cet événement de livraison #${record.id} ?`)) return
    try {
      await deleteHistoryRecord(record.id)
      await loadData()
    } catch {
      setError('Impossible de supprimer cet événement.')
    }
  }

  const filtered = history.filter((record) => {
    const tracking = packages.find((item) => item.id === record.package_id)?.tracking_number ?? ''
    return `${record.status} ${record.comment ?? ''} ${tracking}`.toLowerCase().includes(search.toLowerCase())
  })

  if (loading) return <LoadingState />

  return (
    <div>
      <PageHeader
        title="Historique des livraisons"
        description="Consultez les événements enregistrés pour les colis."
        action={
          <button onClick={openCreate} disabled={packages.length === 0} className="flex items-center gap-2 rounded-lg bg-blue-600 px-4 py-2 text-sm text-white hover:bg-blue-700 disabled:opacity-50">
            <Plus size={18} /> Ajouter un événement
          </button>
        }
      />

      {error && <div className="mb-4"><ErrorState message={error} onRetry={loadData} /></div>}

      <div className="mb-5 flex items-center gap-3 rounded-xl border bg-white px-4 py-3">
        <Search size={18} className="text-slate-400" />
        <input value={search} onChange={(e) => setSearch(e.target.value)} placeholder="Rechercher par suivi, statut ou commentaire..." className="w-full border-0 bg-transparent text-sm outline-none" />
      </div>

      {filtered.length === 0 ? (
        <EmptyState title="Aucun événement trouvé" description="L'historique ne contient aucun événement correspondant." />
      ) : (
        <div className="overflow-x-auto rounded-xl border bg-white">
          <table className="w-full text-left text-sm">
            <thead className="bg-slate-50 text-slate-600">
              <tr>
                <th className="p-4">Colis</th>
                <th className="p-4">Statut</th>
                <th className="p-4">Date</th>
                <th className="p-4">Commentaire</th>
                <th className="p-4">Actions</th>
              </tr>
            </thead>
            <tbody className="divide-y">
              {filtered.map((record) => (
                <tr key={record.id}>
                  <td className="p-4 font-medium">
                    {packages.find((item) => item.id === record.package_id)?.tracking_number ?? `Colis #${record.package_id}`}
                  </td>
                  <td className="p-4"><StatusBadge status={record.status} /></td>
                  <td className="p-4">{new Date(record.changed_at).toLocaleString('fr-FR')}</td>
                  <td className="p-4">{record.comment || '—'}</td>
                  <td className="p-4">
                    <div className="flex gap-2">
                      <button onClick={() => openEdit(record)} className="rounded-lg p-2 text-blue-600 hover:bg-blue-50" title="Modifier"><Pencil size={17} /></button>
                      <button onClick={() => void handleDelete(record)} className="rounded-lg p-2 text-red-600 hover:bg-red-50" title="Supprimer"><Trash2 size={17} /></button>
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
              <h2 className="text-lg font-bold">{editing ? 'Modifier un événement' : 'Ajouter un événement'}</h2>
              <button type="button" onClick={() => setModalOpen(false)}><X size={20} /></button>
            </div>

            <select required value={form.package_id} onChange={(e) => setForm({ ...form, package_id: Number(e.target.value) })} className="w-full rounded-lg border p-3">
              <option value={0}>Choisir un colis</option>
              {packages.map((item) => <option key={item.id} value={item.id}>{item.tracking_number}</option>)}
            </select>

            <input required minLength={2} maxLength={30} placeholder="Statut" value={form.status} onChange={(e) => setForm({ ...form, status: e.target.value })} className="w-full rounded-lg border p-3" />

            <textarea placeholder="Commentaire (facultatif)" value={form.comment} onChange={(e) => setForm({ ...form, comment: e.target.value })} className="w-full rounded-lg border p-3" rows={3} />

            <div className="flex justify-end gap-3">
              <button type="button" onClick={() => setModalOpen(false)} className="rounded-lg border px-4 py-2">Annuler</button>
              <button disabled={saving || form.package_id <= 0} className="rounded-lg bg-blue-600 px-4 py-2 text-white disabled:opacity-50">{saving ? 'Enregistrement...' : 'Enregistrer'}</button>
            </div>
          </form>
        </div>
      )}
    </div>
  )
}
