import { useEffect, useState, type FormEvent } from 'react'
import {
  Plus,
  Pencil,
  Trash2,
  Users,
  X,
  Search,
} from 'lucide-react'

import {
  getClients,
  createClient,
  updateClient,
  deleteClient,
} from '../../services/clientService'

import type {
  Client,
  ClientCreate,
} from '../../types/business'

const emptyForm: ClientCreate = {
  last_name: '',
  first_name: '',
  phone: '',
  email: '',
  address: '',
}

const ManagerClientsPage = () => {
  const [clients, setClients] = useState<Client[]>([])
  const [form, setForm] = useState<ClientCreate>(emptyForm)
  const [editingId, setEditingId] = useState<number | null>(null)
  const [showForm, setShowForm] = useState(false)
  const [search, setSearch] = useState('')
  const [loading, setLoading] = useState(true)
  const [saving, setSaving] = useState(false)
  const [error, setError] = useState('')

  const loadClients = async () => {
    try {
      setError('')
      const data = await getClients()
      setClients(data)
    } catch {
      setError('Impossible de charger les clients.')
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    void loadClients()
  }, [])

  const openCreateForm = () => {
    setEditingId(null)
    setForm(emptyForm)
    setShowForm(true)
    setError('')
  }

  const openEditForm = (client: Client) => {
    setEditingId(client.id)
    setForm({
      last_name: client.last_name,
      first_name: client.first_name,
      phone: client.phone,
      email: client.email ?? '',
      address: client.address ?? '',
    })
    setShowForm(true)
    setError('')
  }

  const handleSubmit = async (event: FormEvent<HTMLFormElement>) => {
    event.preventDefault()
    setSaving(true)
    setError('')

    const payload: ClientCreate = {
      ...form,
      last_name: form.last_name.trim(),
      first_name: form.first_name.trim(),
      phone: form.phone.trim(),
      email: form.email?.trim() || null,
      address: form.address?.trim() || null,
    }

    try {
      if (editingId !== null) {
        await updateClient(editingId, payload)
      } else {
        await createClient(payload)
      }

      setShowForm(false)
      setForm(emptyForm)
      setEditingId(null)
      await loadClients()
    } catch {
      setError('Échec de l’enregistrement. Vérifie les informations saisies.')
    } finally {
      setSaving(false)
    }
  }

  const handleDelete = async (client: Client) => {
    const confirmed = window.confirm(
      `Supprimer le client ${client.first_name} ${client.last_name} ?`,
    )

    if (!confirmed) return

    try {
      setError('')
      await deleteClient(client.id)
      await loadClients()
    } catch {
      setError('Impossible de supprimer ce client. Vérifie ses dépendances.')
    }
  }

  const filteredClients = clients.filter((client) => {
    const query = search.toLowerCase()

    return [
      client.first_name,
      client.last_name,
      client.email ?? '',
      client.phone,
    ].some((value) => value.toLowerCase().includes(query))
  })

  return (
    <div className="space-y-6">
      <div className="flex flex-col justify-between gap-4 sm:flex-row sm:items-center">
        <div>
          <h1 className="text-2xl font-bold text-slate-800">
            Gestion des clients
          </h1>
          <p className="mt-1 text-sm text-slate-500">
            Ajouter, consulter et gérer les clients de SmartLogi.
          </p>
        </div>

        <button
          type="button"
          onClick={openCreateForm}
          className="inline-flex items-center justify-center gap-2 rounded-lg bg-blue-600 px-4 py-2.5 text-sm font-medium text-white hover:bg-blue-700"
        >
          <Plus size={18} />
          Ajouter un client
        </button>
      </div>

      <div className="grid gap-4 sm:grid-cols-2">
        <div className="rounded-xl border border-slate-200 bg-white p-5">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-sm text-slate-500">Total des clients</p>
              <p className="mt-2 text-2xl font-bold text-slate-800">
                {clients.length}
              </p>
            </div>
            <div className="rounded-lg bg-blue-50 p-3 text-blue-600">
              <Users size={24} />
            </div>
          </div>
        </div>
      </div>

      {error && (
        <div className="rounded-lg border border-red-200 bg-red-50 p-3 text-sm text-red-700">
          {error}
        </div>
      )}

      {showForm && (
        <div className="rounded-xl border border-slate-200 bg-white p-6 shadow-sm">
          <div className="mb-5 flex items-center justify-between">
            <h2 className="text-lg font-semibold text-slate-800">
              {editingId !== null ? 'Modifier le client' : 'Nouveau client'}
            </h2>
            <button
              type="button"
              onClick={() => setShowForm(false)}
              className="rounded-lg p-2 text-slate-500 hover:bg-slate-100"
              aria-label="Fermer le formulaire"
            >
              <X size={20} />
            </button>
          </div>

          <form onSubmit={handleSubmit} className="space-y-4">
            <div className="grid gap-4 md:grid-cols-2">
              <label className="space-y-1 text-sm font-medium text-slate-700">
                Nom *
                <input
                  required
                  minLength={2}
                  maxLength={100}
                  value={form.last_name}
                  onChange={(e) =>
                    setForm({ ...form, last_name: e.target.value })
                  }
                  className="w-full rounded-lg border border-slate-300 px-3 py-2 outline-none focus:border-blue-500"
                />
              </label>

              <label className="space-y-1 text-sm font-medium text-slate-700">
                Prénom *
                <input
                  required
                  minLength={2}
                  maxLength={100}
                  value={form.first_name}
                  onChange={(e) =>
                    setForm({ ...form, first_name: e.target.value })
                  }
                  className="w-full rounded-lg border border-slate-300 px-3 py-2 outline-none focus:border-blue-500"
                />
              </label>

              <label className="space-y-1 text-sm font-medium text-slate-700">
                Téléphone *
                <input
                  required
                  minLength={8}
                  maxLength={20}
                  value={form.phone}
                  onChange={(e) =>
                    setForm({ ...form, phone: e.target.value })
                  }
                  className="w-full rounded-lg border border-slate-300 px-3 py-2 outline-none focus:border-blue-500"
                />
              </label>

              <label className="space-y-1 text-sm font-medium text-slate-700">
                Email
                <input
                  type="email"
                  value={form.email ?? ''}
                  onChange={(e) =>
                    setForm({ ...form, email: e.target.value })
                  }
                  className="w-full rounded-lg border border-slate-300 px-3 py-2 outline-none focus:border-blue-500"
                />
              </label>

              <label className="space-y-1 text-sm font-medium text-slate-700 md:col-span-2">
                Adresse
                <input
                  value={form.address ?? ''}
                  onChange={(e) =>
                    setForm({ ...form, address: e.target.value })
                  }
                  className="w-full rounded-lg border border-slate-300 px-3 py-2 outline-none focus:border-blue-500"
                />
              </label>
            </div>

            <div className="flex flex-wrap gap-3">
              <button
                type="submit"
                disabled={saving}
                className="rounded-lg bg-blue-600 px-5 py-2.5 text-sm font-medium text-white hover:bg-blue-700 disabled:cursor-not-allowed disabled:opacity-60"
              >
                {saving ? 'Enregistrement...' : 'Enregistrer'}
              </button>

              <button
                type="button"
                onClick={() => setShowForm(false)}
                className="rounded-lg border border-slate-300 px-5 py-2.5 text-sm font-medium text-slate-600 hover:bg-slate-50"
              >
                Annuler
              </button>
            </div>
          </form>
        </div>
      )}

      <div className="overflow-hidden rounded-xl border border-slate-200 bg-white">
        <div className="border-b border-slate-200 p-4">
          <div className="relative max-w-md">
            <Search
              size={18}
              className="absolute left-3 top-1/2 -translate-y-1/2 text-slate-400"
            />
            <input
              value={search}
              onChange={(e) => setSearch(e.target.value)}
              placeholder="Rechercher un client..."
              className="w-full rounded-lg border border-slate-300 py-2 pl-10 pr-3 text-sm outline-none focus:border-blue-500"
            />
          </div>
        </div>

        {loading ? (
          <p className="p-8 text-center text-sm text-slate-500">
            Chargement des clients...
          </p>
        ) : filteredClients.length === 0 ? (
          <p className="p-8 text-center text-sm text-slate-500">
            Aucun client trouvé.
          </p>
        ) : (
          <div className="overflow-x-auto">
            <table className="w-full min-w-[700px] text-left text-sm">
              <thead className="bg-slate-50 text-slate-600">
                <tr>
                  <th className="px-5 py-3 font-semibold">Client</th>
                  <th className="px-5 py-3 font-semibold">Téléphone</th>
                  <th className="px-5 py-3 font-semibold">Email</th>
                  <th className="px-5 py-3 font-semibold">Adresse</th>
                  <th className="px-5 py-3 text-right font-semibold">Actions</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-100">
                {filteredClients.map((client) => (
                  <tr key={client.id} className="hover:bg-slate-50">
                    <td className="px-5 py-4 font-medium text-slate-800">
                      {client.first_name} {client.last_name}
                    </td>
                    <td className="px-5 py-4 text-slate-600">
                      {client.phone}
                    </td>
                    <td className="px-5 py-4 text-slate-600">
                      {client.email ?? '—'}
                    </td>
                    <td className="px-5 py-4 text-slate-600">
                      {client.address ?? '—'}
                    </td>
                    <td className="px-5 py-4">
                      <div className="flex justify-end gap-2">
                        <button
                          type="button"
                          onClick={() => openEditForm(client)}
                          className="rounded-lg p-2 text-blue-600 hover:bg-blue-50"
                          aria-label="Modifier le client"
                        >
                          <Pencil size={17} />
                        </button>
                        <button
                          type="button"
                          onClick={() => void handleDelete(client)}
                          className="rounded-lg p-2 text-red-600 hover:bg-red-50"
                          aria-label="Supprimer le client"
                        >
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
      </div>
    </div>
  )
}

export default ManagerClientsPage