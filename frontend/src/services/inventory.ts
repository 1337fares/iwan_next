import { refreshCsrfToken } from '../utils/csrf'

export type StockStatus =
  | 'available'
  | 'low_stock'
  | 'out_of_stock'
  | 'unconfigured'

export interface InventorySummary {
  item_count: number
  actual_qty: number
  reserved_qty: number
  projected_qty: number
  stock_value: number
  bin_count: number
  low_stock_count: number
  out_of_stock_count: number
}

export interface Warehouse {
  name: string
  warehouse_name: string
  parent_warehouse: string
  company: string
}

export interface WarehouseStock {
  warehouse: string
  actual_qty: number
  reserved_qty: number
  projected_qty: number
  valuation_rate: number
  stock_value: number
  reorder_level: number | null
  reorder_qty: number | null
  material_request_type: string | null
  stock_status: StockStatus
}

export interface InventoryItem {
  item_code: string
  item_name: string
  item_group: string
  stock_uom: string
  image: string | null
  actual_qty: number
  reserved_qty: number
  projected_qty: number
  stock_value: number
  warehouses_count: number
  stock_status: StockStatus
  warehouse_statuses: WarehouseStock[]
}

export interface ItemStockDetails {
  item_code: string
  item_name: string
  item_group: string
  stock_uom: string
  image: string | null
  stock_status: StockStatus
}

export interface InventoryTotals {
  actual_qty: number
  reserved_qty: number
  projected_qty: number
  stock_value: number
}

interface ApiResponse<T> {
  message: T
  exc?: string
}

interface InventorySummaryResponse {
  success: boolean
  company: string
  summary: InventorySummary
  warehouses: Warehouse[]
}

interface InventoryItemsResponse {
  success: boolean
  company: string
  count: number
  items: InventoryItem[]
  limit: number
  start: number
}

interface ItemDetailsResponse {
  success: boolean
  company: string
  item: ItemStockDetails
  warehouses: WarehouseStock[]
  totals: InventoryTotals
}

export interface SaveReorderSettings {
  item_code: string
  warehouse: string
  reorder_level: number
  reorder_qty: number
  material_request_type: string
}

interface SaveReorderResponse {
  success: boolean
  message: string
  item_code: string
  warehouse: string
  reorder_level: number
  reorder_qty: number
  material_request_type: string
}

async function parseResponse<T>(response: Response): Promise<T> {
  const result = (await response.json()) as ApiResponse<T>

  if (!response.ok) {
    throw new Error(
      result.exc || 'Unable to complete inventory request',
    )
  }

  return result.message
}

async function get<T>(url: string): Promise<T> {
  const response = await fetch(url, {
    method: 'GET',
    credentials: 'same-origin',
    headers: {
      Accept: 'application/json',
    },
  })

  return parseResponse<T>(response)
}

export function getInventorySummary() {
  return get<InventorySummaryResponse>(
    '/api/method/iwan_next.api.inventory.get_inventory_summary',
  )
}

export function getInventoryItems(params: {
  search?: string
  warehouse?: string
  stock_status?: StockStatus | 'in_stock'
  limit?: number
  start?: number
}) {
  const query = new URLSearchParams()

  if (params.search) {
    query.set('search', params.search)
  }

  if (params.warehouse) {
    query.set('warehouse', params.warehouse)
  }

  if (params.stock_status) {
    query.set('stock_status', params.stock_status)
  }

  query.set('limit', String(params.limit ?? 20))
  query.set('start', String(params.start ?? 0))

  return get<InventoryItemsResponse>(
    `/api/method/iwan_next.api.inventory.get_inventory_items?${query.toString()}`,
  )
}

export function getItemStockDetails(itemCode: string) {
  const query = new URLSearchParams({
    item_code: itemCode,
  })

  return get<ItemDetailsResponse>(
    `/api/method/iwan_next.api.inventory.get_item_stock_details?${query.toString()}`,
  )
}

export async function saveItemReorderSettings(
  settings: SaveReorderSettings,
) {
  const csrfToken = await refreshCsrfToken()
  const body = new URLSearchParams({
    item_code: settings.item_code,
    warehouse: settings.warehouse,
    reorder_level: String(settings.reorder_level),
    reorder_qty: String(settings.reorder_qty),
    material_request_type: settings.material_request_type,
  })

  const response = await fetch(
    '/api/method/iwan_next.api.inventory.set_item_reorder_level',
    {
      method: 'POST',
      credentials: 'same-origin',
      headers: {
        Accept: 'application/json',
        'Content-Type': 'application/x-www-form-urlencoded',
        'X-Frappe-CSRF-Token': csrfToken,
      },
      body,
    },
  )

  return parseResponse<SaveReorderResponse>(response)
}
