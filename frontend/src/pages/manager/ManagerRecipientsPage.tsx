
import { useEffect, useState, type FormEvent } from 'react'
import { Pencil, Plus, Search, Trash2, X } from 'lucide-react'

import PageHeader from '../../components/common/PageHeader'
import LoadingState from '../../components/common/LoadingState'
import ErrorState from '../../components/common/ErrorState'
import EmptyState from '../../components/common/EmptyState'

import {
  getRecipients,
  createRecipient,
  updateRecipient,
  deleteRecipient,
} from '../../services/recipientService'

import { getClients } from '../../services/clientService'

import type {
  Recipient,
  Client,
} from '../../types/business'

const initialForm = {
  client_id: 0,
  first_name: '',
  last_name: '',
  phone: '',
  address: '',
  city: '',
}

export default function ManagerRecipientsPage() {
  const [recipients, setRecipients] = useState<Recipient[]>([])
  const [clients, setClients] = useState<Client[]>([])

  const [loading, setLoading] = useState(true)
  const [saving, setSaving] = useState(false)
  const [error, setError] = useState('')
  const [search, setSearch] = useState('')

  const [modalOpen, setModalOpen] = useState(false)
  const [editing, setEditing] = useState<Recipient | null>(null)
  const [form, setForm] = useState(initialForm)

  async function loadData() {
    try {
      setLoading(true)
      setError('')

      const [recipientData, clientData] = await Promise.all([
        getRecipients(),
        getClients(),
      ])

      setRecipients(recipientData)
      setClients(clientData)
    } catch {
      setError('Impossible de charger les destinataires.')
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
      client_id: clients[0]?.id ?? 0,
    })
    setModalOpen(true)
  }

  function openEdit(recipient: Recipient) {
    setEditing(recipient)

    setForm({
      client_id: recipient.client_id,
      first_name: recipient.first_name,
      last_name: recipient.last_name,
      phone: recipient.phone,
      address: recipient.address,
      city: recipient.city,
    })

    setModalOpen(true)
  }

  async function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault()

    try {
      setSaving(true)
      setError('')

      if (editing) {
        await updateRecipient(editing.id, form)
      } else {
        await createRecipient(form)
      }

      setModalOpen(false)
      await loadData()
    } catch {
      setError('Impossible d’enregistrer le destinataire. Vérifiez les informations.')
    } finally {
      setSaving(false)
    }
  }

  async function handleDelete(recipient: Recipient) {
    const confirmed = window.confirm(
      `Supprimer le destinataire ${recipient.first_name} ${recipient.last_name} ?`,
    )

    if (!confirmed) return

    try {
      await deleteRecipient(recipient.id)
      await loadData()
    } catch {
      setError('Impossible de supprimer ce destinataire.')
    }
  }

  const filtered = recipients.filter((recipient) => {
    const client = clients.find((item) => item.id === recipient.client_id)

    const value = [
      recipient.first_name,
      recipient.last_name,
      recipient.phone,
      recipient.city,
      recipient.address,
      client?.first_name,
      client?.last_name,
    ]
      .filter(Boolean)
      .join(' ')
      .toLowerCase()

    return value.includes(search.toLowerCase())
  })

  if (loading) return <LoadingState />

  return (
    <div>
      <PageHeader
        title="Gestion des destinataires"
        description="Gérez les personnes qui reçoivent les colis."
        action={
          <button
            onClick={openCreate}
            disabled={clients.length === 0}
            className="flex items-center gap-2 rounded-lg bg-blue-600 px-4 py-2 text-sm font-medium text-white hover:bg-blue-700 disabled:cursor-not-allowed disabled:opacity-50"
          >
            <Plus size={18} />
            Ajouter un destinataire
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
          placeholder="Rechercher un destinataire..."
          className="w-full border-0 bg-transparent text-sm outline-none"
        />
      </div>

      {filtered.length === 0 ? (
        <EmptyState
          title="Aucun destinataire trouvé"
          description="Ajoutez un destinataire ou modifiez votre recherche."
        />
      ) : (
        <div className="overflow-x-auto rounded-xl border border-slate-200 bg-white">
          <table className="w-full text-left text-sm">
            <thead className="bg-slate-50 text-slate-600">
              <tr>
                <th className="p-4">Destinataire</th>
                <th className="p-4">Téléphone</th>
                <th className="p-4">Ville</th>
                <th className="p-4">Adresse</th>
                <th className="p-4">Client associé</th>
                <th className="p-4">Actions</th>
              </tr>
            </thead>

            <tbody className="divide-y divide-slate-100">
              {filtered.map((recipient) => {
                const client = clients.find(
                  (item) => item.id === recipient.client_id,
                )

                return (
                  <tr key={recipient.id}>
                    <td className="p-4 font-medium">
                      {recipient.first_name} {recipient.last_name}
                    </td>

                    <td className="p-4">{recipient.phone}</td>
                    <td className="p-4">{recipient.city}</td>
                    <td className="p-4">{recipient.address}</td>

                    <td className="p-4">
                      {client
                        ? `${client.first_name} ${client.last_name}`
                        : `Client #${recipient.client_id}`}
                    </td>

                    <td className="p-4">
                      <div className="flex gap-2">
                        <button
                          onClick={() => openEdit(recipient)}
                          title="Modifier"
                          className="rounded-lg p-2 text-blue-600 hover:bg-blue-50"
                        >
                          <Pencil size={17} />
                        </button>

                        <button
                          onClick={() => void handleDelete(recipient)}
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
            className="my-6 max-h-[90vh] w-full max-w-lg space-y-4 overflow-y-auto rounded-2xl bg-white p-6 shadow-xl"
          >
            <div className="flex items-center justify-between">
              <h2 className="text-lg font-bold">
                {editing ? 'Modifier le destinataire' : 'Ajouter un destinataire'}
              </h2>

              <button
                type="button"
                onClick={() => setModalOpen(false)}
              >
                <X size={20} />
              </button>
            </div>

            <select
              required
              value={form.client_id}
              onChange={(event) =>
                setForm({
                  ...form,
                  client_id: Number(event.target.value),
                })
              }
              className="w-full rounded-lg border p-3"
            >
              <option value={0}>Choisir un client</option>

              {clients.map((client) => (
                <option key={client.id} value={client.id}>
                  {client.first_name} {client.last_name}
                </option>
              ))}
            </select>

            <div className="grid gap-4 sm:grid-cols-2">
              <input
                required
                minLength={2}
                maxLength={100}
                placeholder="Prénom"
                value={form.first_name}
                onChange={(event) =>
                  setForm({ ...form, first_name: event.target.value })
                }
                className="rounded-lg border p-3"
              />

              <input
                required
                minLength={2}
                maxLength={100}
                placeholder="Nom"
                value={form.last_name}
                onChange={(event) =>
                  setForm({ ...form, last_name: event.target.value })
                }
                className="rounded-lg border p-3"
              />
            </div>

            <input
              required
              minLength={8}
              maxLength={20}
              placeholder="Téléphone"
              value={form.phone}
              onChange={(event) =>
                setForm({ ...form, phone: event.target.value })
              }
              className="w-full rounded-lg border p-3"
            />

            <input
              required
              minLength={5}
              placeholder="Adresse complète"
              value={form.address}
              onChange={(event) =>
                setForm({ ...form, address: event.target.value })
              }
              className="w-full rounded-lg border p-3"
            />

            <input
              required
              minLength={2}
              maxLength={100}
              placeholder="Ville"
              value={form.city}
              onChange={(event) =>
                setForm({ ...form, city: event.target.value })
              }
              className="w-full rounded-lg border p-3"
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
                disabled={saving || form.client_id <= 0}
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
