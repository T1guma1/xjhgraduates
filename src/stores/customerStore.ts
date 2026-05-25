import { defineStore } from 'pinia'
import { ref } from 'vue'

export interface Customer {
  id: string
  name: string
  phone: string
  email: string
  loanAmount: number
  monthlyIncome: number
  creditScore: number
  employmentYears: number
  existingDebts: number
  createdAt: Date
}

export const useCustomerStore = defineStore('customer', () => {
  const customers = ref<Customer[]>(loadCustomersFromStorage())

  function addCustomer(
    name: string,
    phone: string,
    email: string,
    loanAmount: number,
    monthlyIncome: number,
    creditScore: number,
    employmentYears: number,
    existingDebts: number
  ): Customer {
    const customer: Customer = {
      id: `cust_${Date.now()}`,
      name,
      phone,
      email,
      loanAmount,
      monthlyIncome,
      creditScore,
      employmentYears,
      existingDebts,
      createdAt: new Date()
    }
    customers.value.push(customer)
    persistCustomers()
    return customer
  }

  function updateCustomer(id: string, updates: Partial<Customer>): void {
    const customer = customers.value.find(c => c.id === id)
    if (customer) {
      Object.assign(customer, updates)
      persistCustomers()
    }
  }

  function deleteCustomer(id: string): void {
    customers.value = customers.value.filter(c => c.id !== id)
    persistCustomers()
  }

  function getCustomerById(id: string): Customer | undefined {
    return customers.value.find(c => c.id === id)
  }

  function persistCustomers(): void {
    const serialized = JSON.stringify(customers.value.map(c => ({
      ...c,
      createdAt: c.createdAt.toISOString()
    })))
    localStorage.setItem('customers', serialized)
  }

  function loadCustomersFromStorage(): Customer[] {
    try {
      const stored = localStorage.getItem('customers')
      if (!stored) return []
      const parsed = JSON.parse(stored)
      return parsed.map((c: any) => ({
        ...c,
        createdAt: new Date(c.createdAt)
      }))
    } catch (error) {
      console.error('Failed to load customers from storage:', error)
      return []
    }
  }

  return {
    customers,
    addCustomer,
    updateCustomer,
    deleteCustomer,
    getCustomerById
  }
})
