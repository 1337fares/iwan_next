<script setup lang="ts">
import { computed, reactive, watch } from 'vue'
import {
  Archive,
  RefreshCw,
  CircleCheck,
  ChevronLeft,
  ChevronRight,
  Package,
  TriangleAlert,
  Search,
  X,
} from '@lucide/vue'

import { __ } from '../utils/translation'
import { useInventory } from '../composables/useInventory'

import type {
  StockStatus,
  WarehouseStock,
} from '../services/inventory'

const {
  summary,
  warehouses,
  items,
  search,
  selectedWarehouse,
  selectedStatus,
  toggleStatusFilter,
  toggleWarehouseFilter,
  currentPage,
  totalItems,
  totalPages,
  loadingSummary,
  loadingItems,
  loadingDetails,
  savingReorder,
  error,
  detailsError,
  reorderError,
  reorderSuccess,
  selectedItem,
  selectedItemWarehouses,
  selectedItemTotals,
  loadItemDetails,
  closeDetails,
  saveReorderLevel,
  goToPage,
  refresh,
} = useInventory()

interface ReorderDraft {
  reorderLevel: number
  reorderQty: number
  materialRequestType: string
}

const reorderDrafts = reactive<Record<string, ReorderDraft>>({})

const numberFormatter = computed(() => {
  const language = document.documentElement.lang || 'en'

  return new Intl.NumberFormat(language, {
    maximumFractionDigits: 2,
  })
})

function formatNumber(value: number | null | undefined) {
  return numberFormatter.value.format(value ?? 0)
}

function statusLabel(status?: StockStatus) {
  const safeStatus = status || 'unconfigured'

  const labels: Record<StockStatus, string> = {
    available: __('Available'),
    low_stock: __('Low Stock'),
    out_of_stock: __('Out of Stock'),
    unconfigured: __('Not Configured'),
  }

  return labels[safeStatus]
}

function statusClass(status?: StockStatus) {
  const safeStatus = status || 'unconfigured'
  return `status-${safeStatus.replaceAll('_', '-')}`
}

function statusDescription(status: StockStatus) {
  const descriptions: Record<StockStatus, string> = {
    available: __('Stock is above the reorder level.'),
    low_stock: __('Stock has reached the reorder level.'),
    out_of_stock: __('There is no available physical stock.'),
    unconfigured: __('A reorder level has not been configured.'),
  }

  return descriptions[status]
}

const stats = computed(() => [
  {
    label: __('Stock Items'),
    value: summary.value?.item_count,
    description: __('Active stock items'),
    icon: Package,
    color: 'blue',
    filter: '',
  },
  {
    label: __('Actual Quantity'),
    value: summary.value?.actual_qty,
    description: __('Current physical stock'),
    icon: Archive,
    color: 'green',
    filter: 'in_stock',
  },
  {
    label: __('Low Stock'),
    value: summary.value?.low_stock_count,
    description: __('Products needing replenishment'),
    icon: TriangleAlert,
    color: 'orange',
    filter: 'low_stock',
  },
  {
    label: __('Out of Stock'),
    value: summary.value?.out_of_stock_count,
    description: __('Products with no stock'),
    icon: X,
    color: 'red',
    filter: 'out_of_stock',
  },
])

const firstItemNumber = computed(() =>
  totalItems.value === 0 ? 0 : currentPage.value * 20 + 1,
)

const lastItemNumber = computed(() =>
  Math.min((currentPage.value + 1) * 20, totalItems.value),
)

watch(
  selectedItemWarehouses,
  (rows) => {
    for (const row of rows) {
      reorderDrafts[row.warehouse] = {
        reorderLevel: row.reorder_level ?? 0,
        reorderQty: row.reorder_qty ?? 0,
        materialRequestType: row.material_request_type || 'Purchase',
      }
    }
  },
  { immediate: true },
)

function openDetails(itemCode: string) {
  loadItemDetails(itemCode)
}

async function submitReorder(row: WarehouseStock) {
  const draft = reorderDrafts[row.warehouse]

  if (!selectedItem.value || !draft) return

  if (
    !Number.isFinite(draft.reorderLevel) ||
    !Number.isFinite(draft.reorderQty) ||
    draft.reorderLevel < 0 ||
    draft.reorderQty < 0
  ) {
    return
  }

  await saveReorderLevel({
    item_code: selectedItem.value.item_code,
    warehouse: row.warehouse,
    reorder_level: draft.reorderLevel,
    reorder_qty: draft.reorderQty,
    material_request_type: draft.materialRequestType,
  })
}
</script>

<template>
  <div class="inventory-page">
    <section class="page-header">
      <div>
        <div class="eyebrow">{{ __('INVENTORY MANAGEMENT') }}</div>
        <h1>{{ __('Inventory') }}</h1>
        <p>{{ __('Track items, quantities, and warehouses.') }}</p>

        <div v-if="summary" class="company-label">
          <span class="company-dot"></span>
          {{ __('Company') }}: {{ warehouses[0]?.company || '' }}
        </div>
      </div>

      <button
        class="refresh-button"
        type="button"
        :disabled="loadingSummary || loadingItems"
        @click="refresh"
      >
        <RefreshCw
          class="button-icon"
          :class="{ spinning: loadingSummary || loadingItems }"
        />
        {{ __('Refresh') }}
      </button>
    </section>

    <section class="stats-grid">
      <button
        v-for="stat in stats"
        :key="stat.label"
        type="button"
        class="stat-card"
        :class="[`stat-${stat.color}`, { 'is-active': stat.filter && selectedStatus === stat.filter }]"
        :aria-pressed="Boolean(stat.filter) && selectedStatus === stat.filter"
        @click="toggleStatusFilter(stat.filter as Parameters<typeof toggleStatusFilter>[0])"
      >
        <div class="stat-heading">
          <span>{{ stat.label }}</span>
          <div class="stat-icon">
            <component :is="stat.icon" />
          </div>
        </div>

        <strong>
          {{ loadingSummary && !summary ? '—' : formatNumber(stat.value) }}
        </strong>

        <small>{{ stat.description }}</small>
      </button>
    </section>

    <section class="warehouse-section">
      <div class="section-heading">
        <div>
          <h2>{{ __('Warehouses') }}</h2>
          <p>{{ __('Active storage locations') }}</p>
        </div>
        <span class="section-count">{{ warehouses.length }}</span>
      </div>

      <div class="warehouse-list">
        <button
          v-for="warehouse in warehouses"
          :key="warehouse.name"
          type="button"
          class="warehouse-chip"
          :class="{ 'is-active': selectedWarehouse === warehouse.name }"
          :aria-pressed="selectedWarehouse === warehouse.name"
          @click="toggleWarehouseFilter(warehouse.name)"
        >
          <span class="warehouse-dot"></span>
          {{ warehouse.warehouse_name }}
        </button>

        <span v-if="!warehouses.length && loadingSummary" class="muted">
          {{ __('Loading warehouses...') }}
        </span>
      </div>
    </section>

    <section class="items-section">
      <div class="section-heading items-heading">
        <div>
          <h2>{{ __('Items') }}</h2>
          <p>{{ __('Browse and monitor your stock items.') }}</p>
        </div>

        <span class="result-count">
          {{ formatNumber(totalItems) }} {{ __('items') }}
        </span>
      </div>

      <div class="filters">
        <div class="search-box">
          <Search />
          <input
            v-model="search"
            type="search"
            :placeholder="__('Search by item code, name or barcode...')"
            :aria-label="__('Search inventory')"
          />
          <button
            v-if="search"
            type="button"
            :aria-label="__('Clear search')"
            @click="search = ''"
          >
            <X />
          </button>
        </div>

        <select
          v-model="selectedWarehouse"
          :aria-label="__('Filter by warehouse')"
        >
          <option value="">{{ __('All Warehouses') }}</option>
          <option
            v-for="warehouse in warehouses"
            :key="warehouse.name"
            :value="warehouse.name"
          >
            {{ warehouse.warehouse_name }}
          </option>
        </select>
      </div>

      <div v-if="error" class="error-message">
        <div>
          <strong>{{ __('Unable to load inventory') }}</strong>
          <p>{{ error }}</p>
        </div>
        <button type="button" @click="refresh">
          {{ __('Try Again') }}
        </button>
      </div>

      <div class="table-scroll">
        <table class="inventory-table">
          <thead>
            <tr>
              <th>{{ __('Item') }}</th>
              <th>{{ __('Item Code') }}</th>
              <th>{{ __('Group') }}</th>
              <th>{{ __('Status') }}</th>
              <th class="number-cell">{{ __('Actual Qty') }}</th>
              <th class="number-cell">{{ __('Reserved') }}</th>
              <th class="number-cell">{{ __('Projected') }}</th>
              <th class="number-cell">{{ __('Stock Value') }}</th>
            </tr>
          </thead>

          <tbody>
            <tr v-if="loadingItems">
              <td colspan="8" class="table-message">
                <span class="loading-spinner"></span>
                {{ __('Loading inventory items...') }}
              </td>
            </tr>

            <tr v-else-if="!items.length && !error">
              <td colspan="8" class="table-message empty-message">
                <Package class="empty-icon" />
                <strong>{{ __('No items found') }}</strong>
                <p>{{ __('Try changing your search or warehouse filter.') }}</p>
              </td>
            </tr>

            <tr
              v-for="item in items"
              v-else
              :key="item.item_code"
              class="clickable-row"
              tabindex="0"
              @click="openDetails(item.item_code)"
              @keydown.enter="openDetails(item.item_code)"
              @keydown.space.prevent="openDetails(item.item_code)"
            >
              <td>
                <div class="item-cell">
                  <img
                    v-if="item.image"
                    :src="item.image"
                    :alt="item.item_name"
                    class="item-image"
                  />
                  <div v-else class="item-placeholder">
                    <Package />
                  </div>

                  <div class="item-name">
                    <strong>{{ item.item_name }}</strong>
                    <small>{{ item.stock_uom }}</small>
                  </div>
                </div>
              </td>

              <td class="code-cell">{{ item.item_code }}</td>
              <td>
                <span class="group-label">{{ item.item_group }}</span>
              </td>

              <td>
                <span class="status-badge" :class="statusClass(item.stock_status)">
                  {{ statusLabel(item.stock_status) }}
                </span>
              </td>

              <td class="number-cell quantity-cell">
                {{ formatNumber(item.actual_qty) }}
              </td>
              <td class="number-cell">
                {{ formatNumber(item.reserved_qty) }}
              </td>
              <td class="number-cell projected-cell">
                {{ formatNumber(item.projected_qty) }}
              </td>
              <td class="number-cell value-cell">
                {{ formatNumber(item.stock_value) }}
              </td>
            </tr>
          </tbody>
        </table>
      </div>

      <div class="table-footer">
        <span>
          {{ __('Showing') }}
          {{ formatNumber(firstItemNumber) }}–{{ formatNumber(lastItemNumber) }}
          {{ __('of') }}
          {{ formatNumber(totalItems) }}
        </span>

        <div class="pagination">
          <button
            type="button"
            :disabled="currentPage === 0 || loadingItems"
            @click="goToPage(currentPage - 1)"
          >
            <ChevronLeft />
            {{ __('Previous') }}
          </button>

          <span>
            {{ formatNumber(currentPage + 1) }}
            {{ __('of') }}
            {{ formatNumber(totalPages) }}
          </span>

          <button
            type="button"
            :disabled="currentPage + 1 >= totalPages || loadingItems"
            @click="goToPage(currentPage + 1)"
          >
            {{ __('Next') }}
            <ChevronRight />
          </button>
        </div>
      </div>
    </section>

    <div
      v-if="selectedItem || loadingDetails || detailsError"
      class="modal-backdrop"
      @click.self="closeDetails"
      @keydown.esc="closeDetails"
    >
      <section
        class="details-panel"
        role="dialog"
        aria-modal="true"
        :aria-label="__('Item Details')"
      >
        <header class="details-header">
          <div>
            <div class="eyebrow">{{ __('INVENTORY ITEM') }}</div>
            <h2>{{ selectedItem?.item_name || __('Item Details') }}</h2>
            <p>{{ selectedItem?.item_code || '' }}</p>
          </div>

          <button
            type="button"
            class="close-button"
            :aria-label="__('Close')"
            @click="closeDetails"
          >
            <X />
          </button>
        </header>

        <div v-if="loadingDetails" class="details-loading">
          <span class="loading-spinner"></span>
          {{ __('Loading item details...') }}
        </div>

        <div v-else-if="detailsError" class="error-message details-error">
          {{ detailsError }}
        </div>

        <template v-else-if="selectedItem">
          <div class="detail-summary">
            <div>
              <span>{{ __('Item Code') }}</span>
              <strong>{{ selectedItem.item_code }}</strong>
            </div>
            <div>
              <span>{{ __('Item Group') }}</span>
              <strong>{{ selectedItem.item_group }}</strong>
            </div>
            <div>
              <span>{{ __('Unit') }}</span>
              <strong>{{ selectedItem.stock_uom }}</strong>
            </div>
            <div>
              <span>{{ __('Overall Status') }}</span>
              <strong>
                <span
                  class="status-badge"
                  :class="statusClass(selectedItem.stock_status)"
                >
                  {{ statusLabel(selectedItem.stock_status) }}
                </span>
              </strong>
            </div>
          </div>

          <section class="totals-section">
            <h3>{{ __('Total Stock') }}</h3>
            <div class="totals-grid">
              <div>
                <span>{{ __('Actual Quantity') }}</span>
                <strong>{{ formatNumber(selectedItemTotals?.actual_qty) }}</strong>
              </div>
              <div>
                <span>{{ __('Reserved Quantity') }}</span>
                <strong>{{ formatNumber(selectedItemTotals?.reserved_qty) }}</strong>
              </div>
              <div>
                <span>{{ __('Projected Quantity') }}</span>
                <strong>{{ formatNumber(selectedItemTotals?.projected_qty) }}</strong>
              </div>
              <div>
                <span>{{ __('Stock Value') }}</span>
                <strong>{{ formatNumber(selectedItemTotals?.stock_value) }}</strong>
              </div>
            </div>
          </section>

          <section class="warehouse-details">
            <div class="section-heading">
              <div>
                <h3>{{ __('Warehouse Stock & Reorder Settings') }}</h3>
                <p>{{ __('Configure reorder levels separately for each warehouse.') }}</p>
              </div>
            </div>

            <div
              v-if="!selectedItemWarehouses.length"
              class="no-warehouse-data"
            >
              {{ __('No warehouse stock records found for this item.') }}
            </div>

            <article
              v-for="row in selectedItemWarehouses"
              :key="row.warehouse"
              class="warehouse-detail-card"
            >
              <div class="warehouse-detail-heading">
                <div>
                  <h4>{{ row.warehouse }}</h4>
                  <span
                    class="status-badge"
                    :class="statusClass(row.stock_status)"
                  >
                    {{ statusLabel(row.stock_status) }}
                  </span>
                </div>
                <strong class="warehouse-qty">
                  {{ formatNumber(row.actual_qty) }}
                  <small>{{ selectedItem.stock_uom }}</small>
                </strong>
              </div>

              <div class="warehouse-metrics">
                <div>
                  <span>{{ __('Reserved') }}</span>
                  <strong>{{ formatNumber(row.reserved_qty) }}</strong>
                </div>
                <div>
                  <span>{{ __('Projected') }}</span>
                  <strong>{{ formatNumber(row.projected_qty) }}</strong>
                </div>
                <div>
                  <span>{{ __('Valuation Rate') }}</span>
                  <strong>{{ formatNumber(row.valuation_rate) }}</strong>
                </div>
                <div>
                  <span>{{ __('Stock Value') }}</span>
                  <strong>{{ formatNumber(row.stock_value) }}</strong>
                </div>
              </div>

              <div class="reorder-form">
                <h5>{{ __('Reorder Configuration') }}</h5>

                <div class="reorder-fields">
                  <label>
                    <span>{{ __('Reorder Level') }}</span>
                    <input
                      v-model.number="reorderDrafts[row.warehouse].reorderLevel"
                      type="number"
                      min="0"
                      step="any"
                    />
                  </label>

                  <label>
                    <span>{{ __('Reorder Quantity') }}</span>
                    <input
                      v-model.number="reorderDrafts[row.warehouse].reorderQty"
                      type="number"
                      min="0"
                      step="any"
                    />
                  </label>

                  <label>
                    <span>{{ __('Material Request Type') }}</span>
                    <select
                      v-model="reorderDrafts[row.warehouse].materialRequestType"
                    >
                      <option value="Purchase">{{ __('Purchase') }}</option>
                      <option value="Transfer">{{ __('Transfer') }}</option>
                      <option value="Material Issue">{{ __('Material Issue') }}</option>
                      <option value="Manufacture">{{ __('Manufacture') }}</option>
                    </select>
                  </label>
                </div>

                <button
                  type="button"
                  class="save-button"
                  :disabled="savingReorder"
                  @click="submitReorder(row)"
                >
                  <CircleCheck />
                  {{ savingReorder ? __('Saving...') : __('Save Reorder Settings') }}
                </button>
              </div>
            </article>
          </section>

          <div v-if="reorderError" class="feedback-error">
            {{ reorderError }}
          </div>

          <div v-if="reorderSuccess" class="feedback-success">
            {{ __(reorderSuccess) }}
          </div>
        </template>
      </section>
    </div>
  </div>
</template>

<style scoped>
.inventory-page {
  display: flex;
  flex-direction: column;
  gap: 25px;
  min-width: 0;
  color: var(--iwan-text);
}

.page-header,
.section-heading,
.stat-heading,
.items-heading,
.table-footer,
.details-header,
.warehouse-detail-heading {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 16px;
}

.page-header {
  align-items: flex-start;
}

.eyebrow {
  margin-bottom: 8px;
  color: var(--iwan-muted);
  font-size: 12px;
  font-weight: 800;
  letter-spacing: 1.2px;
}

.page-header h1 {
  margin: 0;
  color: var(--iwan-primary);
  font-size: 32px;
  font-weight: 750;
}

.page-header p,
.section-heading p {
  margin: 7px 0 0;
  color: #78847E;
  font-size: 15px;
}

.company-label {
  display: flex;
  align-items: center;
  gap: 8px;
  margin-top: 14px;
  color: #687572;
  font-size: 13px;
}

.company-dot,
.warehouse-dot {
  width: 8px;
  height: 8px;
  flex-shrink: 0;
  border-radius: 50%;
  background: var(--iwan-muted);
}

.refresh-button,
.save-button {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  gap: 9px;
  border: 0;
  border-radius: 9px;
  background: var(--iwan-primary);
  color: white;
  font-size: 14px;
  font-weight: 650;
  cursor: pointer;
}

.refresh-button {
  padding: 12px 17px;
}

.refresh-button:disabled,
.save-button:disabled {
  opacity: .6;
  cursor: wait;
}

.button-icon {
  width: 18px;
  height: 18px;
}

.spinning {
  animation: spin 1s linear infinite;
}

.stats-grid {
  display: grid;
  grid-template-columns: repeat(4, minmax(0, 1fr));
  gap: 15px;
}

.stat-card {
  appearance: none;
  width: 100%;
  font: inherit;
  text-align: start;
  color: inherit;
  cursor: pointer;
  transition: border-color .15s ease, box-shadow .15s ease, transform .15s ease;
  min-width: 0;
  padding: 20px;
  border: 1px solid var(--iwan-border);
  border-radius: 13px;
  background: white;
}

.stat-card:hover,
.stat-card.is-active {
  border-color: var(--iwan-muted);
  box-shadow: 0 0 0 2px rgba(77, 124, 130, .12);
}

.stat-card:hover {
  transform: translateY(-2px);
}

.stat-heading {
  color: #687572;
  font-size: 14px;
  font-weight: 600;
}

.stat-icon {
  display: grid;
  place-items: center;
  width: 41px;
  height: 41px;
  flex-shrink: 0;
  border-radius: 11px;
}

.stat-icon svg {
  width: 22px;
  height: 22px;
}

.stat-card strong {
  display: block;
  margin-top: 13px;
  color: var(--iwan-primary);
  font-size: 30px;
  font-weight: 750;
  font-variant-numeric: tabular-nums;
  overflow-wrap: anywhere;
}

.stat-card small {
  display: block;
  margin-top: 5px;
  color: #84908A;
  font-size: 12px;
}

.stat-blue .stat-icon {
  color: #3573B8;
  background: #EAF2FC;
}

.stat-green .stat-icon {
  color: #25845A;
  background: #E8F5ED;
}

.stat-orange .stat-icon {
  color: #C77A19;
  background: #FFF3E2;
}

.stat-red .stat-icon {
  color: #C64D4D;
  background: #FCECEC;
}

.warehouse-section,
.items-section {
  overflow: hidden;
  border: 1px solid var(--iwan-border);
  border-radius: 13px;
  background: white;
}

.warehouse-section {
  padding: 21px 23px;
}

.section-heading h2,
.section-heading h3 {
  margin: 0;
  color: var(--iwan-primary);
  font-size: 19px;
  font-weight: 700;
}

.section-heading p {
  font-size: 13px;
}

.section-count,
.result-count {
  padding: 7px 11px;
  border-radius: 7px;
  background: #EDF3F1;
  color: var(--iwan-muted);
  font-size: 13px;
  font-weight: 700;
}

.warehouse-list {
  display: flex;
  flex-wrap: wrap;
  gap: 9px;
  margin-top: 16px;
}

.warehouse-chip {
  appearance: none;
  font-family: inherit;
  cursor: pointer;
  transition: border-color .15s ease, background .15s ease;
  display: inline-flex;
  align-items: center;
  gap: 8px;
  padding: 9px 12px;
  border: 1px solid #E5ECE8;
  border-radius: 8px;
  background: #F7F9F7;
  color: #52615D;
  font-size: 13px;
}

.warehouse-chip:hover,
.warehouse-chip.is-active {
  border-color: var(--iwan-muted);
  background: #EAF2F0;
  color: var(--iwan-primary);
}

.warehouse-dot {
  width: 7px;
  height: 7px;
  background: #8FB5B0;
}

.items-heading {
  padding: 22px 23px;
}

.filters {
  display: flex;
  gap: 12px;
  padding: 0 23px 19px;
}

.search-box {
  display: flex;
  align-items: center;
  flex: 1;
  min-width: 0;
  height: 47px;
  padding: 0 13px;
  border: 1px solid #E1E7E2;
  border-radius: 9px;
  background: #FEFEFD;
}

.search-box:focus-within {
  border-color: var(--iwan-muted);
  box-shadow: 0 0 0 3px rgba(77, 124, 130, .10);
}

.search-box > svg {
  width: 20px;
  height: 20px;
  flex-shrink: 0;
  margin-inline-end: 10px;
  color: #84918D;
}

.search-box input {
  width: 100%;
  min-width: 0;
  height: 100%;
  border: 0;
  outline: 0;
  background: transparent;
  color: var(--iwan-text);
  font-size: 14px;
}

.search-box button,
.close-button {
  display: grid;
  place-items: center;
  flex-shrink: 0;
  border: 0;
  border-radius: 7px;
  background: transparent;
  color: #77827E;
  cursor: pointer;
}

.search-box button {
  width: 30px;
  height: 30px;
}

.search-box button svg {
  width: 18px;
  height: 18px;
}

.filters select {
  width: 225px;
  max-width: 42%;
  padding: 0 12px;
  border: 1px solid #E1E7E2;
  border-radius: 9px;
  background: white;
  color: #52615D;
  font-size: 13px;
}

.table-scroll {
  width: 100%;
  overflow-x: auto;
}

.inventory-table {
  width: 100%;
  border-collapse: collapse;
  text-align: start;
  white-space: nowrap;
}

.inventory-table thead {
  background: #F5F7F4;
}

.inventory-table th {
  padding: 15px 14px;
  border-top: 1px solid #EAEFEA;
  border-bottom: 1px solid #EAEFEA;
  color: #64716B;
  font-size: 12px;
  font-weight: 750;
  text-align: start;
}

.inventory-table td {
  padding: 13px 14px;
  border-bottom: 1px solid #EEF1ED;
  color: #46534D;
  font-size: 13px;
}

.inventory-table tbody tr:last-child td {
  border-bottom: 0;
}

.clickable-row {
  cursor: pointer;
  transition: background .15s ease;
}

.clickable-row:hover,
.clickable-row:focus {
  outline: none;
  background: #F5F9F6;
}

.number-cell {
  text-align: end !important;
  font-variant-numeric: tabular-nums;
}

.item-cell {
  display: flex;
  align-items: center;
  gap: 10px;
  min-width: 190px;
}

.item-image,
.item-placeholder {
  width: 39px;
  height: 39px;
  flex-shrink: 0;
  border-radius: 8px;
  object-fit: cover;
}

.item-placeholder {
  display: grid;
  place-items: center;
  background: #EDF3F0;
  color: var(--iwan-muted);
}

.item-placeholder svg {
  width: 21px;
  height: 21px;
}

.item-name {
  display: flex;
  flex-direction: column;
  gap: 4px;
  white-space: normal;
}

.item-name strong {
  color: #35423E;
  font-size: 13px;
  font-weight: 650;
}

.item-name small {
  color: #84908A;
  font-size: 11px;
}

.code-cell {
  color: #687A73 !important;
  font-variant-numeric: tabular-nums;
}

.group-label {
  display: inline-block;
  padding: 5px 8px;
  border-radius: 6px;
  background: #F0F4F0;
  color: #586E65;
  font-size: 11px;
}

.status-badge {
  display: inline-flex;
  align-items: center;
  padding: 6px 9px;
  border-radius: 20px;
  font-size: 11px;
  font-weight: 700;
  white-space: nowrap;
}

.status-available {
  background: #E8F5ED;
  color: #24764D;
}

.status-low-stock {
  background: #FFF2DF;
  color: #A96512;
}

.status-out-of-stock {
  background: #FCEAEA;
  color: #B43F3F;
}

.status-unconfigured {
  background: #EDF1F2;
  color: #64747A;
}

.quantity-cell,
.value-cell {
  color: var(--iwan-primary) !important;
  font-weight: 700;
}

.projected-cell {
  font-weight: 600;
}

.table-message {
  height: 145px;
  text-align: center !important;
  color: #84908A !important;
}

.empty-message strong {
  display: block;
  margin-top: 8px;
  color: #52615D;
}

.empty-message p {
  margin: 6px 0;
  font-size: 12px;
}

.empty-icon {
  display: block;
  width: 29px;
  height: 29px;
  margin: 0 auto;
  color: #8FB5B0;
}

.loading-spinner {
  display: inline-block;
  width: 18px;
  height: 18px;
  margin-inline-end: 8px;
  vertical-align: middle;
  border: 2px solid #DCE8E3;
  border-top-color: var(--iwan-muted);
  border-radius: 50%;
  animation: spin .8s linear infinite;
}

.table-footer {
  padding: 16px 22px;
  border-top: 1px solid #EEF0EC;
  color: #75817C;
  font-size: 12px;
}

.pagination {
  display: flex;
  align-items: center;
  gap: 12px;
}

.pagination button {
  display: inline-flex;
  align-items: center;
  gap: 5px;
  padding: 8px 10px;
  border: 1px solid #E1E8E3;
  border-radius: 7px;
  background: white;
  color: var(--iwan-primary);
  font-size: 12px;
  cursor: pointer;
}

.pagination button svg {
  width: 15px;
  height: 15px;
}

.pagination button:disabled {
  color: #B5BDB9;
  cursor: not-allowed;
  background: #F8F9F7;
}

.pagination span {
  font-variant-numeric: tabular-nums;
}

.error-message,
.feedback-error {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
  margin: 0 22px 15px;
  padding: 14px;
  border: 1px solid #F0DAD5;
  border-radius: 9px;
  background: #FBF1EF;
  color: #8A4942;
  font-size: 13px;
}

.error-message p {
  margin: 5px 0 0;
}

.error-message button {
  padding: 8px 11px;
  border: 1px solid #E6C7C0;
  border-radius: 7px;
  background: white;
  color: #8A4942;
  cursor: pointer;
}

.muted {
  color: #84908A;
  font-size: 13px;
}

/* Item details modal */

.modal-backdrop {
  position: fixed;
  z-index: 1000;
  inset: 0;
  display: flex;
  justify-content: flex-end;
  background: rgba(24, 38, 35, .45);
  backdrop-filter: blur(2px);
}

.details-panel {
  display: flex;
  flex-direction: column;
  width: min(760px, 100%);
  height: 100%;
  overflow-y: auto;
  padding: 26px;
  background: #FAFCFA;
  box-shadow: -10px 0 35px rgba(0, 0, 0, .12);
}

.details-header {
  align-items: flex-start;
  padding-bottom: 20px;
  border-bottom: 1px solid #E5EBE6;
}

.details-header h2 {
  margin: 0;
  color: var(--iwan-primary);
  font-size: 23px;
  font-weight: 750;
}

.details-header p {
  margin: 6px 0 0;
  color: #7B8982;
  font-size: 13px;
}

.close-button {
  width: 38px;
  height: 38px;
  background: #EDF2EF;
}

.close-button svg {
  width: 21px;
  height: 21px;
}

.details-loading {
  padding: 35px 10px;
  color: #78847E;
  text-align: center;
}

.detail-summary {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 12px;
  padding: 19px 0;
}

.detail-summary > div,
.totals-grid > div {
  display: flex;
  flex-direction: column;
  gap: 7px;
  padding: 13px;
  border: 1px solid #E7ECE7;
  border-radius: 9px;
  background: white;
}

.detail-summary span,
.totals-grid span,
.warehouse-metrics span {
  color: #829089;
  font-size: 11px;
}

.detail-summary strong,
.totals-grid strong,
.warehouse-metrics strong {
  color: #354B43;
  font-size: 14px;
  overflow-wrap: anywhere;
}

.totals-section {
  padding: 17px;
  border: 1px solid #E4EBE5;
  border-radius: 11px;
  background: white;
}

.totals-section h3,
.warehouse-details h3 {
  margin: 0;
  color: var(--iwan-primary);
  font-size: 16px;
  font-weight: 750;
}

.totals-grid {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 9px;
  margin-top: 13px;
}

.warehouse-details {
  margin-top: 23px;
}

.warehouse-details > .section-heading {
  margin-bottom: 13px;
}

.warehouse-detail-card {
  margin-bottom: 14px;
  padding: 17px;
  border: 1px solid #E2EAE4;
  border-radius: 11px;
  background: white;
}

.warehouse-detail-heading {
  align-items: flex-start;
}

.warehouse-detail-heading h4 {
  margin: 0 0 9px;
  color: #344B42;
  font-size: 15px;
}

.warehouse-qty {
  color: var(--iwan-primary);
  font-size: 21px;
  font-variant-numeric: tabular-nums;
}

.warehouse-qty small {
  color: #84908A;
  font-size: 11px;
}

.warehouse-metrics {
  display: grid;
  grid-template-columns: repeat(4, minmax(0, 1fr));
  gap: 8px;
  margin-top: 15px;
  padding-bottom: 15px;
  border-bottom: 1px solid #EDF0EC;
}

.warehouse-metrics > div {
  display: flex;
  flex-direction: column;
  gap: 6px;
}

.warehouse-metrics strong {
  font-size: 12px;
}

.reorder-form {
  padding-top: 15px;
}

.reorder-form h5 {
  margin: 0 0 12px;
  color: var(--iwan-primary);
  font-size: 14px;
}

.reorder-fields {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 11px;
}

.reorder-fields label {
  display: flex;
  flex-direction: column;
  gap: 6px;
}

.reorder-fields label:last-child {
  grid-column: 1 / -1;
}

.reorder-fields label span {
  color: #718078;
  font-size: 12px;
  font-weight: 600;
}

.reorder-fields input,
.reorder-fields select {
  width: 100%;
  min-width: 0;
  height: 40px;
  padding: 0 10px;
  border: 1px solid #DDE6DF;
  border-radius: 7px;
  outline-color: var(--iwan-muted);
  background: white;
  color: #354B43;
  font-size: 13px;
}

.save-button {
  width: 100%;
  margin-top: 13px;
  padding: 11px;
}

.save-button svg {
  width: 17px;
  height: 17px;
}

.feedback-error,
.feedback-success {
  margin: 12px 0 0;
  padding: 12px;
  border-radius: 8px;
  font-size: 13px;
}

.feedback-error {
  border: 1px solid #F0DAD5;
  background: #FBF1EF;
  color: #8A4942;
}

.feedback-success {
  border: 1px solid #CDE8D5;
  background: #EDF8F0;
  color: #287447;
}

.no-warehouse-data {
  padding: 20px;
  border: 1px dashed #D9E2DC;
  border-radius: 9px;
  color: #78847E;
  font-size: 13px;
  text-align: center;
}

@keyframes spin {
  to {
    transform: rotate(360deg);
  }
}

@media (max-width: 1050px) {
  .stats-grid {
    grid-template-columns: repeat(2, minmax(0, 1fr));
  }
}

@media (max-width: 650px) {
  .inventory-page {
    gap: 18px;
  }

  .page-header h1 {
    font-size: 27px;
  }

  .page-header p {
    font-size: 13px;
  }

  .refresh-button {
    padding: 10px;
    font-size: 12px;
  }

  .stats-grid {
    gap: 9px;
  }

  .stat-card {
    padding: 14px;
  }

  .stat-card strong {
    font-size: 24px;
  }

  .stat-heading {
    font-size: 12px;
  }

  .stat-icon {
    width: 34px;
    height: 34px;
  }

  .warehouse-section {
    padding: 17px;
  }

  .filters {
    flex-direction: column;
    padding-inline: 15px;
  }

  .filters select {
    width: 100%;
    max-width: none;
    height: 44px;
  }

  .items-heading {
    padding: 17px 15px;
  }

  .table-footer {
    align-items: flex-start;
    flex-direction: column;
    padding: 15px;
  }

  .pagination {
    width: 100%;
    justify-content: space-between;
  }

  .details-panel {
    padding: 18px;
  }

  .warehouse-metrics {
    grid-template-columns: repeat(2, minmax(0, 1fr));
  }
}

@media (max-width: 380px) {
  .stats-grid {
    grid-template-columns: 1fr;
  }

  .detail-summary,
  .totals-grid,
  .reorder-fields {
    grid-template-columns: 1fr;
  }

  .reorder-fields label:last-child {
    grid-column: auto;
  }
}
</style>
