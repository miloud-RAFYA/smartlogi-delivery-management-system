
import { useCallback, useEffect, useState, type FormEvent } from 'react'
import { Pencil, X, Search, MapPin, RefreshCw } from 'lucide-react'

import { useAuth } from '../../contexts/AuthContext'
import {
  getRecipientsByClient,
  updateRecipient,
} from '../../services/recipientService'

import type { Recipient } from '../../types/business'

interface RecipientForm {
  last_name: string
  first_name: string
  phone: string
  address: string
  city: string
}

const emptyForm: RecipientForm = {
  last_name: '',
  first_name: '',
  phone: '',
  address: '',
  city: '',
}

const ClientRecipientsPage = () => {
  const { user } = useAuth()
  const clientId = user?.client_id ?? null

  const [recipients, setRecipients] = useState<Recipient[]>([])
  const [form, setForm] = useState<RecipientForm>(emptyForm)
  const [editingId, setEditingId] = useState<number | null>(null)
  const [showForm, setShowForm] = useState(false)
  const [search, setSearch] = useState('')
  const [loading, setLoading] = useState(true)
  const [saving, setSaving] = useState(false)
  const [error, setError] = useState('')
  const [success, setSuccess] = useState('')

  const loadRecipients = useCallback(async () => {
    if (clientId === null) {
      setRecipients([])
      setError('Aucun profil client associé à ce compte.')
      setLoading(false)
      return
    }

    try {
      setLoading(true)
      setError('')

      const data = await getRecipientsByClient(clientId)
      setRecipients(data)
    } catch {
      setError('Impossible de charger vos destinataires.')
    } finally {
      setLoading(false)
    }
  }, [clientId])

  useEffect(() => {
    void loadRecipients()
  }, [loadRecipients])

  const openEditForm = (recipient: Recipient) => {
    setEditingId(recipient.id)

    setForm({
      last_name: recipient.last_name,
      first_name: recipient.first_name,
      phone: recipient.phone,
      address: recipient.address,
      city: recipient.city,
    })

    setShowForm(true)
    setError('')
    setSuccess('')
  }

  const closeForm = () => {
    setShowForm(false)
    setEditingId(null)
    setForm(emptyForm)
  }

  const handleSubmit = async (event: FormEvent<HTMLFormElement>) => {
    event.preventDefault()

    if (editingId === null) {
      setError('Aucun destinataire sélectionné.')
      return
    }

    try {
      setSaving(true)
      setError('')
      setSuccess('')

      await updateRecipient(editingId, {
        last_name: form.last_name.trim(),
        first_name: form.first_name.trim(),
        phone: form.phone.trim(),
        address: form.address.trim(),
        city: form.city.trim(),
      })

      closeForm()
      setSuccess('Destinataire modifié avec succès.')

      await loadRecipients()
    } catch {
      setError(
        'Échec de la modification. Vérifiez vos informations et vos permissions.'
      )
    } finally {
      setSaving(false)
    }
  }

  const filteredRecipients = recipients.filter((recipient) => {
    const query = search.toLowerCase().trim()

    return [
      recipient.first_name,
      recipient.last_name,
      recipient.phone,
      recipient.city,
      recipient.address,
    ].some((value) => value.toLowerCase().includes(query))
  })

  return (
    <div className="space-y-6">
      <div className="flex flex-col justify-between gap-4 sm:flex-row sm:items-center">
        <div>
          <h1 className="text-2xl font-bold text-slate-800">
            Mes destinataires
          </h1>

          <p className="mt-1 text-sm text-slate-500">
            Consultez et gérez les informations de vos destinataires.
          </p>
        </div>

        <button
          type="button"
          onClick={() => void loadRecipients()}
          disabled={loading || clientId === null}
          className="inline-flex items-center justify-center gap-2 rounded-lg border border-slate-300 px-4 py-2.5 text-sm font-medium text-slate-700 hover:bg-slate-50 disabled:opacity-50"
        >
          <RefreshCw size={17} />
          Actualiser
        </button>
      </div>

      <div className="rounded-xl border border-slate-200 bg-white p-5">
        <div className="flex items-center gap-3">
          <div className="rounded-lg bg-blue-50 p-3 text-blue-600">
            <MapPin size={23} />
          </div>

          <div>
            <p className="text-sm text-slate-500">
              Nombre de destinataires
            </p>

            <p className="text-2xl font-bold text-slate-800">
              {recipients.length}
            </p>
          </div>
        </div>
      </div>

      {error && (
        <div className="rounded-lg border border-red-200 bg-red-50 p-3 text-sm text-red-700">
          {error}
        </div>
      )}

      {success && (
        <div className="rounded-lg border border-green-200 bg-green-50 p-3 text-sm text-green-700">
          {success}
        </div>
      )}

      {showForm && (
        <div className="rounded-xl border border-slate-200 bg-white p-6 shadow-sm">
          <div className="mb-5 flex items-center justify-between">
            <h2 className="text-lg font-semibold text-slate-800">
              Modifier le destinataire
            </h2>

            <button
              type="button"
              onClick={closeForm}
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
                Ville *
                <input
                  required
                  minLength={2}
                  maxLength={100}
                  value={form.city}
                  onChange={(e) =>
                    setForm({ ...form, city: e.target.value })
                  }
                  className="w-full rounded-lg border border-slate-300 px-3 py-2 outline-none focus:border-blue-500"
                />
              </label>

              <label className="space-y-1 text-sm font-medium text-slate-700 md:col-span-2">
                Adresse complète *
                <input
                  required
                  minLength={5}
                  value={form.address}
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
                className="rounded-lg bg-blue-600 px-5 py-2.5 text-sm font-medium text-white hover:bg-blue-700 disabled:opacity-60"
              >
                {saving ? 'Enregistrement...' : 'Enregistrer'}
              </button>

              <button
                type="button"
                onClick={closeForm}
                disabled={saving}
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
              placeholder="Rechercher un destinataire..."
              className="w-full rounded-lg border border-slate-300 py-2 pl-10 pr-3 text-sm outline-none focus:border-blue-500"
            />
          </div>
        </div>

        {loading ? (
          <p className="p-8 text-center text-sm text-slate-500">
            Chargement des destinataires...
          </p>
        ) : filteredRecipients.length === 0 ? (
          <p className="p-8 text-center text-sm text-slate-500">
            Aucun destinataire trouvé.
          </p>
        ) : (
          <div className="overflow-x-auto">
            <table className="w-full min-w-[700px] text-left text-sm">
              <thead className="bg-slate-50 text-slate-600">
                <tr>
                  <th className="px-5 py-3 font-semibold">Destinataire</th>
                  <th className="px-5 py-3 font-semibold">Téléphone</th>
                  <th className="px-5 py-3 font-semibold">Ville</th>
                  <th className="px-5 py-3 font-semibold">Adresse</th>
                  <th className="px-5 py-3 text-right font-semibold">
                    Actions
                  </th>
                </tr>
              </thead>

              <tbody className="divide-y divide-slate-100">
                {filteredRecipients.map((recipient) => (
                  <tr key={recipient.id} className="hover:bg-slate-50">
                    <td className="px-5 py-4 font-medium text-slate-800">
                      {recipient.first_name} {recipient.last_name}
                    </td>

                    <td className="px-5 py-4 text-slate-600">
                      {recipient.phone}
                    </td>

                    <td className="px-5 py-4 text-slate-600">
                      {recipient.city}
                    </td>

                    <td className="max-w-xs truncate px-5 py-4 text-slate-600">
                      {recipient.address}
                    </td>

                    <td className="px-5 py-4">
                      <div className="flex justify-end">
                        <button
                          type="button"
                          onClick={() => openEditForm(recipient)}
                          className="rounded-lg p-2 text-blue-600 hover:bg-blue-50"
                          aria-label="Modifier le destinataire"
                        >
                          <Pencil size={17} />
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

export default ClientRecipientsPage
