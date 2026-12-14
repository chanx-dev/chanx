Ecosystem
=========

This package, chanx, is the Python server. Four companion projects build on the protocol and the AsyncAPI
schema it generates.

chanx-js: TypeScript clients and servers
----------------------------------------

`chanx-js <https://js.chanx.dev/>`_ implements the same protocol in
TypeScript, on both ends:

- **Client**: ``@chanx-js/codegen`` turns your server's AsyncAPI schema into typed channel
  descriptors, and ``@chanx-js/client`` connects with them, in the browser, React, Vue,
  Svelte, Solid or a Node service. It works against a chanx server with no Node server
  involved.
- **Server**: ``@chanx-js/server`` runs consumers on Node with ``ws``, Express, Koa,
  Fastify, Hono, NestJS, Bun and Deno, and its Redis layer can share groups with chanx.

.. code-block:: bash

    pnpm add @chanx-js/client
    pnpm add -D @chanx-js/codegen
    npx @chanx-js/codegen http://localhost:8000/asyncapi.json -o src/generated

.. code-block:: tsx

    import { useChannel, useTopic } from '@chanx-js/client/react';

    import { chat, topicHub } from './generated';

    function ChatRoom({ room }: { room: string }) {
      const { lastMessage, send } = useChannel(chat, { params: { room } });
      const lobby = useTopic(topicHub, topicHub.topics.roomTopic.with({ room_name: room }));
      // Messages, params and topics are all typed from the schema.
    }

It speaks chanx's :doc:`wire protocol <protocol>` directly: the envelope, replies matched to requests by
``ref``, topic subscriptions that resume after a reconnect, and one shared socket for a
channel's topics. Requests on plain channels need chanx 2.11.2 or later, which every 201.x is.

For a Python client, use the built-in :doc:`user-guide/client-generator`.

chanx-go: Go servers and clients
--------------------------------

`chanx-go <https://go.chanx.dev/>`_ implements the same protocol in Go:

- **Server**: messages are structs and a consumer is a struct of ``Handle...`` methods, on
  net/http (chi, gorilla/mux), gin, echo or Fiber. It emits the same AsyncAPI document as
  chanx, and its Redis layer shares groups with chanx processes.
- **Client**: ``chanx-codegen`` turns a server's AsyncAPI schema, from chanx or chanx-go,
  into a typed Go client.

.. code-block:: bash

    go run go.chanx.dev/v2/cmd/chanx-codegen@latest -o ./chatclient http://localhost:8000/asyncapi.json

chanx-rs: Rust servers and clients
----------------------------------

`chanx-rs <https://rs.chanx.dev/>`_ implements the same protocol in Rust:

- **Server**: messages are structs and a consumer is an ``impl`` block of handler methods,
  on axum, actix-web, warp, poem, salvo, Rocket or hyper. It emits the same AsyncAPI
  document as chanx, and its Redis layers share groups with chanx processes.
- **Client**: ``chanx-codegen`` turns any chanx server's AsyncAPI schema into a typed Rust
  client.

.. code-block:: bash

    cargo install chanx-codegen
    curl -s http://localhost:8000/asyncapi.json | chanx-codegen -o src/chat_client -

chanx-kit: copy-in components
-----------------------------

`chanx-kit <https://kit.chanx.dev/>`_ is a registry of ready-made
WebSocket components built on chanx: AG-UI agents, presence, room chat, notifications and
more. Kits are copied into your project with `copit <https://github.com/huynguyengl99/copit>`_,
so the code is yours to read and change.

.. code-block:: bash

    uvx copit registry add chanx-kit github:chanx-dev/chanx-kit@v0.1.0 --to app/ws_kits
    uvx copit add @chanx-kit/notification
