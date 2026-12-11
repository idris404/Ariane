import { useMutation, useQueryClient } from '@tanstack/react-query'
import { LOGOUT_ERROR_MESSAGE } from '../../constants/auth'
import { logout } from '../utils/auth'
import { importedData } from '../utils/importedData'
import { authKeys } from '../utils/queryKeys'

// Clearing the current user makes RequireAuth redirect to login.
export function useLogout() {
  const queryClient = useQueryClient()
  const mutation = useMutation({
    mutationFn: logout,
    onSuccess: () => {
      // Clear health-like data from memory before the next session.
      queryClient.removeQueries({ predicate: (query) => query.queryKey[0] !== authKeys.all[0] })
      queryClient.setQueryData(authKeys.currentUser, null)
      importedData.reset()
    },
  })
  return {
    logout: () => mutation.mutate(),
    isPending: mutation.isPending,
    errorMessage: mutation.isError ? LOGOUT_ERROR_MESSAGE : undefined,
  }
}
