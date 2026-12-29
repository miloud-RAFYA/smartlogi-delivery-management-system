
import { useEffect, useState, type FormEvent } from 'react'
import { Pencil, Plus, Search, Trash2, X } from 'lucide-react'

import PageHeader from '../../components/common/PageHeader'
import LoadingState from '../../components/common/LoadingState'
import ErrorState from '../../components/common/ErrorState'
import EmptyState from '../../components/common/EmptyState'
import StatusBadge from '../../components/common/StatusBadge'

import {
  getPackages,
  createPackage,
  updatePackage,
  deletePackage,
} from '../../services/packageService'
import { getClients } from '../../services/clientService'
import { getRecipients } from '../../services/recipientService'
import { getZones } from '../../services/zoneService'
import { getDeliveries } from '../../services/deliveryService'

import type {
  Package,
  Client,
  Recipient,
  Zone,
  Delivery,
} from '../../types/business'

const initialForm = {
  tracking_number: '',
  description: '',
  weight: 1,
  status: 'pending',
  priority: 'normal',
  destination_city: '',
  client_id: 0,
  recipient_id: 0,
  zone_id: 0,
  delivery_id: null as number | null,
}

export default function ManagerPackagesPage() {
  const [packages, setPackages] = useState<Package[]>([])
  const [clients, setClients] = useState<Client[]>([])
  const [recipients, setRecipients] = useState<Recipient[]>([])
  const [zones, setZones] = useState<Zone[]>([])
  const [deliveries, setDeliveries] = useState<Delivery[]>([])

  const [loading, setLoading] = useState(true)
  const [saving, setSaving] = useState(false)
  const [error, setError] = useState('')
  const [search, setSearch] = useState('')

  const [modalOpen, setModalOpen] = useState(false)
  const [editing, setEditing] = useState<Package | null>(null)
  const [form, setForm] = useState(initialForm)

  async function loadData() {
    try {
      setLoading(true)
      setError('')

      const [
        packageData,
        clientData,
        recipientData,
        zoneData,
        deliveryData,
      ] = await Promise.all([
        getPackages(),
        getClients(),
        getRecipients(),
        getZones(),
        getDeliveries(),
      ])

      setPackages(packageData)
      setClients(clientData)
      setRecipients(recipientData)
      setZones(zoneData)
      setDeliveries(deliveryData)
    } catch {
      setError('Impossible de charger les données nécessaires aux colis.')
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    void loadData()
  }, [])

  const availableRecipients = recipients.filter(
    (recipient) => recipient.client_id === form.client_id,
  )

  function openCreate() {
    setEditing(null)
    setForm({
      ...initialForm,
      client_id: clients[0]?.id ?? 0,
      recipient_id: 0,
      zone_id: zones[0]?.id ?? 0,
    })
    setModalOpen(true)
  }

  function openEdit(item: Package) {
    setEditing(item)

    setForm({
      tracking_number: item.tracking_number,
      description: item.description ?? '',
      weight: Number(item.weight),
      status: item.status,
      priority: item.priority,
      destination_city: item.destination_city,
      client_id: item.client_id,
      recipient_id: item.recipient_id,
      zone_id: item.zone_id,
      delivery_id: item.delivery_id,
    })

    setModalOpen(true)
  }

  async function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault()

    try {
      setSaving(true)
      setError('')

      const payload = {
        ...form,
        description: form.description || null,
        delivery_proof: editing?.delivery_proof ?? null,
      }

      if (editing) {
        await updatePackage(editing.id, payload)
      } else {
        await createPackage(payload)
      }

      setModalOpen(false)
      await loadData()
    } catch {
      setError('Impossible d’enregistrer le colis. Vérifiez les informations saisies.')
    } finally {
      setSaving(false)
    }
  }

  async function handleDelete(item: Package) {
    if (!window.confirm(`Supprimer le colis ${item.tracking_number} ?`)) {
      return
    }

    try {
      await deletePackage(item.id)
      await loadData()
    } catch {
      setError('Impossible de supprimer ce colis.')
    }
  }

  const filteredPackages = packages.filter((item) => {
    const client = clients.find((c) => c.id === item.client_id)

    const text = [
      item.tracking_number,
      item.destination_city,
      item.status,
      client?.first_name,
      client?.last_name,
    ]
      .filter(Boolean)
      .join(' ')
      .toLowerCase()

    return text.includes(search.toLowerCase())
  })

  if (loading) return <LoadingState />

  return (
    <div>
      <PageHeader
        title="Gestion des colis"
        description="Créez, affectez et gérez les colis de livraison."
        action={
          <button
            onClick={openCreate}
            disabled={!clients.length || !zones.length}
            className="flex items-center gap-2 rounded-lg bg-blue-600 px-4 py-2 text-sm font-medium text-white hover:bg-blue-700 disabled:cursor-not-allowed disabled:opacity-50"
          >
            <Plus size={18} />
            Ajouter un colis
          </button>
        }
      />

      {error && (
        <div className="mb-4">
          <ErrorState message={error} onRetry={loadData} />
        </div>
      )}

      <div className="mb-5 flex items-center gap-3 rounded-xl border border-slate-200 bg-white px-4 py-3">
        <Search size={18} className="text-slate-400" />
        <input
          value={search}
          onChange={(event) => setSearch(event.target.value)}
          placeholder="Rechercher un colis, une ville ou un client..."
          className="w-full border-0 bg-transparent text-sm outline-none"
        />
      </div>

      {filteredPackages.length === 0 ? (
        <EmptyState
          title="Aucun colis trouvé"
          description="Aucun colis ne correspond à votre recherche."
        />
      ) : (
        <div className="overflow-x-auto rounded-xl border border-slate-200 bg-white">
          <table className="w-full text-left text-sm">
            <thead className="bg-slate-50 text-slate-600">
              <tr>
                <th className="p-4">N° suivi</th>
                <th className="p-4">Client</th>
                <th className="p-4">Destination</th>
                <th className="p-4">Poids</th>
                <th className="p-4">Priorité</th>
                <th className="p-4">Statut</th>
                <th className="p-4">Livreur</th>
                <th className="p-4">Actions</th>
              </tr>
            </thead>

            <tbody className="divide-y divide-slate-100">
              {filteredPackages.map((item) => {
                const client = clients.find(
                  (c) => c.id === item.client_id,
                )

                const delivery = deliveries.find(
                  (d) => d.id === item.delivery_id,
                )

                return (
                  <tr key={item.id}>
                    <td className="p-4 font-medium">
                      {item.tracking_number}
                    </td>

                    <td className="p-4">
                      {client
                        ? `${client.first_name} ${client.last_name}`
                        : `Client #${item.client_id}`}
                    </td>

                    <td className="p-4">{item.destination_city}</td>
                    <td className="p-4">{item.weight} kg</td>
                    <td className="p-4">{item.priority}</td>

                    <td className="p-4">
                      <StatusBadge status={item.status} />
                    </td>

                    <td className="p-4">
                      {delivery
                        ? `${delivery.first_name} ${delivery.last_name}`
                        : 'Non affecté'}
                    </td>

                    <td className="p-4">
                      <div className="flex gap-2">
                        <button
                          onClick={() => openEdit(item)}
                          title="Modifier"
                          className="rounded-lg p-2 text-blue-600 hover:bg-blue-50"
                        >
                          <Pencil size={17} />
                        </button>

                        <button
                          onClick={() => void handleDelete(item)}
                          title="Supprimer"
                          className="rounded-lg p-2 text-red-600 hover:bg-red-50"
                        >
                          <Trash2 size={17} />
                        </button>
                      </div>
                    </td>
                  </tr>
                )
              })}
            </tbody>
          </table>
        </div>
      )}

      {modalOpen && (
        <div className="fixed inset-0 z-50 flex items-center justify-center overflow-y-auto bg-black/40 p-4">
          <form
            onSubmit={handleSubmit}
            className="my-6 max-h-[90vh] w-full max-w-2xl space-y-4 overflow-y-auto rounded-2xl bg-white p-6 shadow-xl"
          >
            <div className="flex items-center justify-between">
              <h2 className="text-lg font-bold">
                {editing ? 'Modifier le colis' : 'Créer un colis'}
              </h2>

              <button
                type="button"
                onClick={() => setModalOpen(false)}
              >
                <X size={20} />
              </button>
            </div>

            <div className="grid gap-4 sm:grid-cols-2">
              <input
                required
                minLength={2}
                maxLength={50}
                placeholder="Numéro de suivi"
                value={form.tracking_number}
                onChange={(e) =>
                  setForm({ ...form, tracking_number: e.target.value })
                }
                className="rounded-lg border p-3"
              />

              <input
                required
                type="number"
                min="0.01"
                step="0.01"
                placeholder="Poids en kg"
                value={form.weight}
                onChange={(e) =>
                  setForm({ ...form, weight: Number(e.target.value) })
                }
                className="rounded-lg border p-3"
              />

              <select
                required
                value={form.client_id}
                onChange={(e) =>
                  setForm({
                    ...form,
                    client_id: Number(e.target.value),
                    recipient_id: 0,
                  })
                }
                className="rounded-lg border p-3"
              >
                <option value={0}>Choisir un client</option>
                {clients.map((client) => (
                  <option key={client.id} value={client.id}>
                    {client.first_name} {client.last_name}
                  </option>
                ))}
              </select>

              <select
                required
                value={form.recipient_id}
                onChange={(e) =>
                  setForm({
                    ...form,
                    recipient_id: Number(e.target.value),
                  })
                }
                className="rounded-lg border p-3"
              >
                <option value={0}>Choisir un destinataire</option>
                {availableRecipients.map((recipient) => (
                  <option key={recipient.id} value={recipient.id}>
                    {recipient.first_name} {recipient.last_name} — {recipient.city}
                  </option>
                ))}
              </select>

              <select
                required
                value={form.zone_id}
                onChange={(e) =>
                  setForm({ ...form, zone_id: Number(e.target.value) })
                }
                className="rounded-lg border p-3"
              >
                <option value={0}>Choisir une zone</option>
                {zones.map((zone) => (
                  <option key={zone.id} value={zone.id}>
                    {zone.name} — {zone.city}
                  </option>
                ))}
              </select>

              <select
                value={form.delivery_id ?? ''}
                onChange={(e) =>
                  setForm({
                    ...form,
                    delivery_id: e.target.value
                      ? Number(e.target.value)
                      : null,
                  })
                }
                className="rounded-lg border p-3"
              >
                <option value="">Non affecté</option>
                {deliveries
                  .filter((delivery) => delivery.is_active)
                  .map((delivery) => (
                    <option key={delivery.id} value={delivery.id}>
                      {delivery.first_name} {delivery.last_name}
                    </option>
                  ))}
              </select>

              <input
                required
                minLength={2}
                maxLength={100}
                placeholder="Ville de destination"
                value={form.destination_city}
                onChange={(e) =>
                  setForm({ ...form, destination_city: e.target.value })
                }
                className="rounded-lg border p-3"
              />

              <input
                required
                placeholder="Priorité (ex. normal)"
                value={form.priority}
                onChange={(e) =>
                  setForm({ ...form, priority: e.target.value })
                }
                className="rounded-lg border p-3"
              />

              <input
                required
                placeholder="Statut (ex. pending)"
                value={form.status}
                onChange={(e) =>
                  setForm({ ...form, status: e.target.value })
                }
                className="rounded-lg border p-3"
              />
            </div>

            <textarea
              placeholder="Description du colis (facultative)"
              value={form.description}
              onChange={(e) =>
                setForm({ ...form, description: e.target.value })
              }
              className="w-full rounded-lg border p-3"
              rows={3}
            />

            <div className="flex justify-end gap-3">
              <button
                type="button"
                onClick={() => setModalOpen(false)}
                className="rounded-lg border px-4 py-2"
              >
                Annuler
              </button>

              <button
                disabled={
                  saving ||
                  form.client_id <= 0 ||
                  form.recipient_id <= 0 ||
                  form.zone_id <= 0 ||
                  form.weight <= 0
                }
                className="rounded-lg bg-blue-600 px-4 py-2 text-white disabled:opacity-50"
              >
                {saving ? 'Enregistrement...' : 'Enregistrer'}
              </button>
            </div>
          </form>
        </div>
      )}
    </div>
  )
}
