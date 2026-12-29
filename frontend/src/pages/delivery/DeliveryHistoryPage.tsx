
import { useCallback, useEffect, useState } from 'react'
import { History, RefreshCw } from 'lucide-react'

import { getDeliveryHistory } from '../../services/historyService'
import type { DeliveryHistory } from '../../types/business'

const DeliveryHistoryPage = () => {
  const [records, setRecords] = useState<DeliveryHistory[]>([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')

  const loadHistory = useCallback(async () => {
    try {
      setLoading(true)
      setError('')
      const data = await getDeliveryHistory()
      setRecords(data)
    } catch {
      setError("Impossible de charger votre historique.")
    } finally {
      setLoading(false)
    }
  }, [])

  useEffect(() => {
    void loadHistory()
  }, [loadHistory])

  return (
    <div className="space-y-6">
      <div className="flex flex-col justify-between gap-4 sm:flex-row sm:items-center">
        <div>
          <h1 className="text-2xl font-bold text-slate-900">
            Mon historique
          </h1>
          <p className="mt-1 text-sm text-slate-500">
            Consultez les événements de vos livraisons.
          </p>
        </div>

        <button
          onClick={() => void loadHistory()}
          disabled={loading}
          className="inline-flex items-center gap-2 rounded-lg border border-slate-300 px-4 py-2 text-sm hover:bg-slate-50 disabled:opacity-50"
        >
          <RefreshCw size={16} />
          Actualiser
        </button>
      </div>

      <div className="rounded-xl border border-slate-200 bg-white p-5">
        <div className="flex items-center gap-3">
          <History className="text-blue-600" size={25} />
          <div>
            <p className="text-sm text-slate-500">Événements enregistrés</p>
            <p className="text-2xl font-bold text-slate-900">
              {records.length}
            </p>
          </div>
        </div>
      </div>

      {error && (
        <div className="rounded-lg border border-red-200 bg-red-50 p-3 text-sm text-red-700">
          {error}
        </div>
      )}

      <div className="overflow-hidden rounded-xl border border-slate-200 bg-white">
        {loading ? (
          <p className="p-8 text-center text-sm text-slate-500">
            Chargement de l'historique...
          </p>
        ) : records.length === 0 ? (
          <p className="p-8 text-center text-sm text-slate-500">
            Aucun événement enregistré.
          </p>
        ) : (
          <div className="overflow-x-auto">
            <table className="w-full min-w-[650px] text-left text-sm">
              <thead className="bg-slate-50 text-slate-600">
                <tr>
                  <th className="px-5 py-3">Colis ID</th>
                  <th className="px-5 py-3">Statut</th>
                  <th className="px-5 py-3">Commentaire</th>
                  <th className="px-5 py-3">Date</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-100">
                {records.map((record) => (
                  <tr key={record.id} className="hover:bg-slate-50">
                    <td className="px-5 py-4 font-medium">
                      #{record.package_id}
                    </td>
                    <td className="px-5 py-4">
                      <span className="rounded-full bg-blue-50 px-3 py-1 text-xs font-medium text-blue-700">
                        {record.status}
                      </span>
                    </td>
                    <td className="px-5 py-4 text-slate-600">
                      {record.comment || '—'}
                    </td>
                    <td className="px-5 py-4 text-slate-500">
                      {new Date(record.changed_at).toLocaleString('fr-FR')}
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

export default DeliveryHistoryPage
