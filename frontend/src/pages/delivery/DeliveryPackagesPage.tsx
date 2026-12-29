
import { useCallback, useEffect, useState } from 'react'
import { Package, RefreshCw, Search } from 'lucide-react'

import { getPackages } from '../../services/packageService'
import type { Package as PackageType } from '../../types/business'

const DeliveryPackagesPage = () => {
  const [packages, setPackages] = useState<PackageType[]>([])
  const [search, setSearch] = useState('')
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')

  const loadPackages = useCallback(async () => {
    try {
      setLoading(true)
      setError('')
      const data = await getPackages()
      setPackages(data)
    } catch {
      setError('Impossible de charger vos livraisons.')
    } finally {
      setLoading(false)
    }
  }, [])

  useEffect(() => {
    void loadPackages()
  }, [loadPackages])

  const filteredPackages = packages.filter((item) =>
    [
      item.tracking_number,
      item.destination_city,
      item.status,
      item.description ?? '',
    ].some((value) => value.toLowerCase().includes(search.toLowerCase().trim())),
  )

  return (
    <div className="space-y-6">
      <div className="flex flex-col justify-between gap-4 sm:flex-row sm:items-center">
        <div>
          <h1 className="text-2xl font-bold text-slate-900">
            Mes livraisons
          </h1>
          <p className="mt-1 text-sm text-slate-500">
            Consultez les colis qui vous sont assignés.
          </p>
        </div>

        <button
          onClick={() => void loadPackages()}
          disabled={loading}
          className="inline-flex items-center gap-2 rounded-lg border border-slate-300 px-4 py-2 text-sm hover:bg-slate-50 disabled:opacity-50"
        >
          <RefreshCw size={16} />
          Actualiser
        </button>
      </div>

      <div className="rounded-xl border border-slate-200 bg-white p-5">
        <div className="flex items-center gap-3">
          <Package className="text-blue-600" size={25} />
          <div>
            <p className="text-sm text-slate-500">Livraisons assignées</p>
            <p className="text-2xl font-bold text-slate-900">
              {packages.length}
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
        <div className="border-b border-slate-200 p-4">
          <div className="relative max-w-md">
            <Search
              size={17}
              className="absolute left-3 top-1/2 -translate-y-1/2 text-slate-400"
            />
            <input
              value={search}
              onChange={(event) => setSearch(event.target.value)}
              placeholder="Rechercher une livraison..."
              className="w-full rounded-lg border border-slate-300 py-2 pl-10 pr-3 text-sm outline-none focus:border-blue-500"
            />
          </div>
        </div>

        {loading ? (
          <p className="p-8 text-center text-sm text-slate-500">
            Chargement des livraisons...
          </p>
        ) : filteredPackages.length === 0 ? (
          <p className="p-8 text-center text-sm text-slate-500">
            Aucune livraison trouvée.
          </p>
        ) : (
          <div className="overflow-x-auto">
            <table className="w-full min-w-[750px] text-left text-sm">
              <thead className="bg-slate-50 text-slate-600">
                <tr>
                  <th className="px-5 py-3">N° suivi</th>
                  <th className="px-5 py-3">Destination</th>
                  <th className="px-5 py-3">Poids</th>
                  <th className="px-5 py-3">Priorité</th>
                  <th className="px-5 py-3">Statut</th>
                  <th className="px-5 py-3">Créé le</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-100">
                {filteredPackages.map((item) => (
                  <tr key={item.id} className="hover:bg-slate-50">
                    <td className="px-5 py-4 font-medium text-blue-700">
                      {item.tracking_number}
                    </td>
                    <td className="px-5 py-4">{item.destination_city}</td>
                    <td className="px-5 py-4">{item.weight}</td>
                    <td className="px-5 py-4">{item.priority}</td>
                    <td className="px-5 py-4">
                      <span className="rounded-full bg-blue-50 px-3 py-1 text-xs font-medium text-blue-700">
                        {item.status}
                      </span>
                    </td>
                    <td className="px-5 py-4 text-slate-500">
                      {new Date(item.created_at).toLocaleDateString('fr-FR')}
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

export default DeliveryPackagesPage
