import {
  Button,
  Container,
  EmptyState,
  Flex,
  Heading,
  Table,
  VStack,
} from "@chakra-ui/react";
import { useQuery } from "@tanstack/react-query";
import { createFileRoute, useNavigate } from "@tanstack/react-router";
import { FiSearch } from "react-icons/fi";
import { z } from "zod";

import { CvsService } from "@/client";
import { CvActionsMenu } from "@/components/Common/CvActionsMenu";
import AddCv from "@/components/CVs/AddCv";
import PendingCvs from "@/components/Pending/PendingCvs";
import {
  PaginationItems,
  PaginationNextTrigger,
  PaginationPrevTrigger,
  PaginationRoot,
} from "@/components/ui/pagination.tsx";

const cvsSearchSchema = z.object({
  page: z.number().catch(1),
});

const PER_PAGE = 5;

function getCvsQueryOptions({ page }: { page: number }) {
  return {
    queryFn: () =>
      CvsService.readCvs({ skip: (page - 1) * PER_PAGE, limit: PER_PAGE }),
    queryKey: ["cvs", { page }],
  };
}

export const Route = createFileRoute("/_layout/cvs/")({
  component: Cvs,
  validateSearch: (search) => cvsSearchSchema.parse(search),
});

function CvsTable() {
  const navigate = useNavigate({ from: Route.fullPath });
  const { page } = Route.useSearch();

  const { data, isLoading, isPlaceholderData } = useQuery({
    ...getCvsQueryOptions({ page }),
    placeholderData: (prevData) => prevData,
  });

  const setPage = (page: number) =>
    navigate({
      search: (prev: { [key: string]: string }) => ({ ...prev, page }),
    });

  const cvs = data?.data.slice(0, PER_PAGE) ?? [];
  const count = data?.count ?? 0;

  if (isLoading) {
    return <PendingCvs />;
  }

  if (cvs.length === 0) {
    return (
      <EmptyState.Root>
        <EmptyState.Content>
          <EmptyState.Indicator>
            <FiSearch />
          </EmptyState.Indicator>
          <VStack textAlign="center">
            <EmptyState.Title>You don't have any CVs yet</EmptyState.Title>
            <EmptyState.Description>
              Add a new CV to get started
            </EmptyState.Description>
          </VStack>
        </EmptyState.Content>
      </EmptyState.Root>
    );
  }

  return (
    <>
      <Table.Root size={{ base: "sm", md: "md" }}>
        <Table.Header>
          <Table.Row>
            <Table.ColumnHeader w="sm">ID</Table.ColumnHeader>
            <Table.ColumnHeader w="sm">Name</Table.ColumnHeader>
            <Table.ColumnHeader w="sm">Description</Table.ColumnHeader>
            <Table.ColumnHeader w="sm">Content</Table.ColumnHeader>
            <Table.ColumnHeader w="sm">Actions</Table.ColumnHeader>
          </Table.Row>
        </Table.Header>
        <Table.Body>
          {cvs?.map((cv) => (
            <Table.Row key={cv.id} opacity={isPlaceholderData ? 0.5 : 1}>
              <Table.Cell truncate maxW="sm">
                {cv.id}
              </Table.Cell>
              <Table.Cell truncate maxW="sm">
                <Button
                  variant="ghost"
                  size="sm"
                  onClick={() => navigate({ to: `/cvs/${cv.id}` })}
                  _hover={{ textDecoration: "underline" }}
                  p={0}
                  h="auto"
                  minW="auto"
                >
                  {cv.name}
                </Button>
              </Table.Cell>
              <Table.Cell
                color={!cv.description ? "gray" : "inherit"}
                truncate
                maxW="20%"
              >
                {cv.description || "N/A"}
              </Table.Cell>
              <Table.Cell
                color={!cv.content ? "gray" : "inherit"}
                truncate
                maxW="10rem"
              >
                {cv.content || "N/A"}
              </Table.Cell>
              <Table.Cell>
                <CvActionsMenu cv={cv} />
              </Table.Cell>
            </Table.Row>
          ))}
        </Table.Body>
      </Table.Root>
      <Flex justifyContent="flex-end" mt={4}>
        <PaginationRoot
          count={count}
          pageSize={PER_PAGE}
          onPageChange={({ page }) => setPage(page)}
        >
          <Flex>
            <PaginationPrevTrigger />
            <PaginationItems />
            <PaginationNextTrigger />
          </Flex>
        </PaginationRoot>
      </Flex>
    </>
  );
}

function Cvs() {
  return (
    <Container maxW="full">
      <Heading size="lg" pt={12}>
        CVs Management
      </Heading>
      <AddCv />
      <CvsTable />
    </Container>
  );
}

export default Cvs;
